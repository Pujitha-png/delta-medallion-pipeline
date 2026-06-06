"""Flask API for Lakehouse Explorer."""
import os
import logging
from pathlib import Path

import duckdb
from flask import Flask, jsonify, request
from flask_cors import CORS
from deltalake import DeltaTable

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Define paths
BASE_DIR = Path(__file__).parent.parent.parent
LAKEHOUSE_DIR = BASE_DIR / "data" / "lakehouse"
TABLES = {
    "bronze": LAKEHOUSE_DIR / "bronze",
    "silver": LAKEHOUSE_DIR / "silver",
    "silver_corrected": LAKEHOUSE_DIR / "silver_corrected",
}


def get_table_path(table_name: str) -> Path:
    """Get the path for a table."""
    if table_name not in TABLES:
        raise ValueError(f"Unknown table: {table_name}")
    return TABLES[table_name]


def table_exists(table_path: Path) -> bool:
    """Check if a Delta table exists."""
    return (table_path / "_delta_log").exists()


# ============================================================================
# Health Check
# ============================================================================
@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    try:
        return jsonify({
            "status": "healthy",
            "message": "Lakehouse Explorer API is running"
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500


# ============================================================================
# Endpoint 1: List Versions
# ============================================================================
@app.route("/api/tables/<table_name>/versions", methods=["GET"])
def get_table_versions(table_name):
    """
    Get transaction history for a table.
    
    Returns:
        JSON array of version objects with version, timestamp, and operation.
    """
    try:
        table_path = get_table_path(table_name)
        
        if not table_exists(table_path):
            return jsonify({
                "error": f"Table '{table_name}' does not exist"
            }), 404
        
        # Load table and get history
        delta_table = DeltaTable(str(table_path))
        history = delta_table.history()
        
        # Convert to response format
        versions = []
        for entry in history:
            version_obj = {
                "version": entry.get("version", 0),
                "timestamp": entry.get("timestamp", 0),
                "operation": entry.get("operation", "UNKNOWN")
            }
            versions.append(version_obj)
        
        logger.info(f"Retrieved {len(versions)} versions for table '{table_name}'")
        return jsonify(versions), 200
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error retrieving versions: {e}")
        return jsonify({"error": str(e)}), 500


# ============================================================================
# Endpoint 2: Get Version Metadata
# ============================================================================
@app.route("/api/tables/<table_name>/versions/<int:version_id>", methods=["GET"])
def get_version_metadata(table_name, version_id):
    """
    Get metadata (schema, row count) for a specific table version.
    
    Returns:
        JSON object with rowCount and schema.
    """
    try:
        table_path = get_table_path(table_name)
        
        if not table_exists(table_path):
            return jsonify({
                "error": f"Table '{table_name}' does not exist"
            }), 404
        
        # Load table at specific version
        delta_table = DeltaTable(str(table_path))
        try:
            versioned_table = delta_table.load_as_version(version_id)
            df = versioned_table.to_pandas()
        except Exception:
            # If version loading fails, try loading latest and proceeding
            logger.warning(f"Could not load version {version_id}, using latest")
            df = delta_table.to_pandas()
        
        # Get row count
        row_count = len(df)
        
        # Get schema
        schema = {}
        for col in df.columns:
            dtype = str(df[col].dtype)
            # Map pandas dtypes to more readable names
            dtype_map = {
                "object": "string",
                "int64": "int64",
                "float64": "float64",
                "bool": "boolean",
                "datetime64[ns]": "timestamp"
            }
            schema[col] = dtype_map.get(dtype, dtype)
        
        response = {
            "rowCount": row_count,
            "schema": schema
        }
        
        logger.info(f"Retrieved metadata for table '{table_name}' version {version_id}")
        return jsonify(response), 200
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error retrieving metadata: {e}")
        return jsonify({"error": str(e)}), 500


# ============================================================================
# Endpoint 3: Execute Query
# ============================================================================
@app.route("/api/tables/<table_name>/query", methods=["POST"])
def execute_query(table_name):
    """
    Execute a read-only SQL query against a specific table version.
    
    Request body:
        {
            "query": "SELECT * FROM table WHERE ...",
            "version": 2
        }
    
    Returns:
        JSON array of result rows.
    """
    try:
        table_path = get_table_path(table_name)
        
        if not table_exists(table_path):
            return jsonify({
                "error": f"Table '{table_name}' does not exist"
            }), 404
        
        # Parse request
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400
        
        query = data.get("query", "").strip()
        version = data.get("version")
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        # Validate query is read-only
        query_upper = query.upper().strip()
        forbidden_keywords = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE"]
        for keyword in forbidden_keywords:
            if query_upper.startswith(keyword):
                return jsonify({
                    "error": "Only read-only queries are allowed"
                }), 400
        
        # Execute query using DuckDB
        conn = duckdb.connect(":memory:")
        
        # Register the Delta table with DuckDB
        delta_path = str(table_path)
        
        # Replace 'table' placeholder with the actual Delta path reference
        if "table" in query_upper:
            # Create a reference to the Delta table in DuckDB
            if version is not None:
                # Try to use version-specific query
                query = query.replace(
                    "table",
                    f"deltalake.read_delta('{delta_path}', version={version})"
                )
            else:
                query = query.replace(
                    "table",
                    f"deltalake.read_delta('{delta_path}')"
                )
        
        logger.info(f"Executing query on '{table_name}': {query[:100]}...")
        
        # Execute the query
        result = conn.execute(query).fetchall()
        columns = [desc[0] for desc in conn.description] if conn.description else []
        
        # Convert to list of dicts
        result_list = [dict(zip(columns, row)) for row in result]
        
        logger.info(f"Query executed successfully, returned {len(result_list)} rows")
        return jsonify(result_list), 200
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error executing query: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        try:
            conn.close()
        except:
            pass


# ============================================================================
# Error Handlers
# ============================================================================
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_ENV", "production") == "development"
    
    logger.info(f"Starting Flask API server on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
