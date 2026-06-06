"""
Examples of how to interact with the Delta Lakehouse Explorer API.
Run this script to see example API calls and responses.
"""

import json
from pathlib import Path
from typing import Dict, Any, List

# Example helper functions
def print_example(title: str, method: str, endpoint: str, body: Dict = None):
    """Print an API example."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")
    
    # Show curl command
    if body:
        body_json = json.dumps(body, indent=2)
        print(f"curl -X {method} http://localhost:5000{endpoint} \\")
        print(f"  -H 'Content-Type: application/json' \\")
        print(f"  -d '{json.dumps(body)}'")
    else:
        print(f"curl -X {method} http://localhost:5000{endpoint}")
    
    print("\n")


def main():
    """Print API usage examples."""
    
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  API Usage Examples - Delta Lakehouse Explorer".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    
    print("\nNote: Make sure the Flask API is running:")
    print("  $ flask run")
    print("\nThen run these examples in another terminal.")
    
    # Example 1: Health Check
    print_example(
        "1. Health Check",
        "GET",
        "/api/health"
    )
    print("""Expected Response (200):
{
  "status": "healthy",
  "message": "Lakehouse Explorer API is running"
}
""")
    
    # Example 2: List Table Versions
    print_example(
        "2. List All Versions of Silver Table",
        "GET",
        "/api/tables/silver/versions"
    )
    print("""Expected Response (200):
[
  {
    "version": 4,
    "timestamp": 1672617600000,
    "operation": "WRITE"
  },
  {
    "version": 3,
    "timestamp": 1672531200000,
    "operation": "WRITE"
  },
  ...
]
""")
    
    # Example 3: Get Version Metadata
    print_example(
        "3. Get Schema and Row Count for Silver Table Version 2",
        "GET",
        "/api/tables/silver/versions/2"
    )
    print("""Expected Response (200):
{
  "rowCount": 2500,
  "schema": {
    "id": "string",
    "type": "string",
    "created_at": "timestamp",
    "actor_id": "int64",
    "actor_login": "string",
    "repo_id": "int64",
    "repo_name": "string",
    "public": "boolean",
    "device_fingerprint": "string",
    "day": "int64"
  }
}
""")
    
    # Example 4: List Bronze table versions
    print_example(
        "4. List All Versions of Bronze Table",
        "GET",
        "/api/tables/bronze/versions"
    )
    print("See Example 2 for response format")
    
    # Example 5: Query latest version
    print_example(
        "5. Query Latest Silver Table - Event Type Distribution",
        "POST",
        "/api/tables/silver/query",
        {
            "query": "SELECT type, COUNT(*) as event_count FROM table GROUP BY type ORDER BY event_count DESC LIMIT 10",
            "version": None
        }
    )
    print("""Expected Response (200):
[
  {"type": "PushEvent", "event_count": 1250},
  {"type": "CreateEvent", "event_count": 980},
  {"type": "PullRequestEvent", "event_count": 620},
  {"type": "IssuesEvent", "event_count": 450},
  {"type": "WatchEvent", "event_count": 200}
]
""")
    
    # Example 6: Query specific version
    print_example(
        "6. Query Silver Table Version 1 - Top Repositories",
        "POST",
        "/api/tables/silver/query",
        {
            "query": "SELECT repo_name, COUNT(*) as event_count FROM table GROUP BY repo_name ORDER BY event_count DESC LIMIT 5",
            "version": 1
        }
    )
    print("""Expected Response (200):
[
  {"repo_name": "python/cpython", "event_count": 450},
  {"repo_name": "golang/go", "event_count": 380},
  {"repo_name": "kubernetes/kubernetes", "event_count": 320},
  {"repo_name": "flutter/flutter", "event_count": 280},
  {"repo_name": "torvalds/linux", "event_count": 170}
]
""")
    
    # Example 7: Query with WHERE clause
    print_example(
        "7. Query Silver Table - Events by Actor",
        "POST",
        "/api/tables/silver/query",
        {
            "query": "SELECT actor_login, COUNT(*) as events FROM table WHERE type = 'PushEvent' GROUP BY actor_login ORDER BY events DESC LIMIT 5",
            "version": None
        }
    )
    print("""Expected Response (200):
[
  {"actor_login": "user1", "events": 150},
  {"actor_login": "user3", "events": 120},
  {"actor_login": "user2", "events": 95},
  {"actor_login": "user4", "events": 80},
  {"actor_login": "user5", "events": 60}
]
""")
    
    # Example 8: Query time travel to clean version
    print_example(
        "8. Query Silver_Corrected Table - All Records",
        "POST",
        "/api/tables/silver_corrected/query",
        {
            "query": "SELECT COUNT(*) as total_records FROM table"
        }
    )
    print("""Expected Response (200):
[
  {"total_records": 5000}
]
""")
    
    # Example 9: Query with aggregation
    print_example(
        "9. Query Bronze Table - Event Statistics",
        "POST",
        "/api/tables/bronze/query",
        {
            "query": """
SELECT 
  day,
  type,
  COUNT(*) as event_count,
  COUNT(DISTINCT actor_id) as unique_actors
FROM table
GROUP BY day, type
ORDER BY day, event_count DESC
LIMIT 20
""",
            "version": None
        }
    )
    print("""Expected Response (200):
[
  {"day": 1, "type": "PushEvent", "event_count": 250, "unique_actors": 4},
  {"day": 1, "type": "CreateEvent", "event_count": 200, "unique_actors": 3},
  ...
]
""")
    
    # Example 10: Compare versions
    print_example(
        "10. Compare Row Counts - Before and After Bad Batch",
        "POST",
        "/api/tables/silver/query",
        {
            "query": "SELECT COUNT(*) as row_count FROM table",
            "version": 4  # Before Day 5 bad batch
        }
    )
    print("""First call with version=4:
[
  {"row_count": 4000}
]

Then without version (latest, includes corruption):
[
  {"row_count": 5000}
]

Then for silver_corrected (recovered):
[
  {"row_count": 5000}
]
""")
    
    # Python examples
    print("\n" + "="*70)
    print("  PYTHON REQUESTS EXAMPLES")
    print("="*70 + "\n")
    
    print("""
import requests
import json

BASE_URL = "http://localhost:5000"

# Health check
response = requests.get(f"{BASE_URL}/api/health")
print(response.json())

# List versions
response = requests.get(f"{BASE_URL}/api/tables/silver/versions")
versions = response.json()
print(f"Found {len(versions)} versions")

# Get metadata
response = requests.get(f"{BASE_URL}/api/tables/silver/versions/2")
metadata = response.json()
print(f"Row count: {metadata['rowCount']}")
print(f"Columns: {list(metadata['schema'].keys())}")

# Execute query
response = requests.post(
    f"{BASE_URL}/api/tables/silver/query",
    json={
        "query": "SELECT type, COUNT(*) FROM table GROUP BY type",
        "version": None
    }
)
results = response.json()
for row in results:
    print(f"{row['type']}: {row['COUNT(*)']} events")

# Query specific version
response = requests.post(
    f"{BASE_URL}/api/tables/silver/query",
    json={
        "query": "SELECT COUNT(*) as cnt FROM table",
        "version": 2
    }
)
count = response.json()[0]['cnt']
print(f"Records in version 2: {count}")
""")
    
    # Common queries reference
    print("\n" + "="*70)
    print("  COMMON QUERIES")
    print("="*70 + "\n")
    
    common_queries = {
        "Count records": "SELECT COUNT(*) as total FROM table",
        
        "Unique event types": "SELECT DISTINCT type FROM table",
        
        "Events per day": "SELECT day, COUNT(*) as cnt FROM table GROUP BY day",
        
        "Top actors": "SELECT actor_login, COUNT(*) as cnt FROM table GROUP BY actor_login ORDER BY cnt DESC LIMIT 10",
        
        "Top repositories": "SELECT repo_name, COUNT(*) as cnt FROM table GROUP BY repo_name ORDER BY cnt DESC LIMIT 10",
        
        "Public vs private": "SELECT public, COUNT(*) as cnt FROM table GROUP BY public",
        
        "Records with device_fingerprint": "SELECT COUNT(*) as cnt FROM table WHERE device_fingerprint IS NOT NULL",
        
        "Records without device_fingerprint": "SELECT COUNT(*) as cnt FROM table WHERE device_fingerprint IS NULL",
        
        "Corrupted records (Day 5)": "SELECT COUNT(*) as cnt FROM table WHERE actor_login LIKE 'corrupted_%'",
        
        "Clean records": "SELECT COUNT(*) as cnt FROM table WHERE actor_login NOT LIKE 'corrupted_%'",
    }
    
    for desc, query in common_queries.items():
        print(f"• {desc}")
        print(f"  SELECT ... → {query[:60]}{'...' if len(query) > 60 else ''}\n")
    
    # Tips
    print("\n" + "="*70)
    print("  TIPS & TROUBLESHOOTING")
    print("="*70 + "\n")
    
    print("""
1. The "table" placeholder is automatically replaced with the Delta path
   ✓ SELECT * FROM table          (correct)
   ✗ SELECT * FROM bronze         (incorrect, use 'table')

2. Version parameter is optional
   ✓ {"query": "...", "version": 2}     (query version 2)
   ✓ {"query": "...", "version": null}  (query latest)
   ✓ {"query": "..."}                   (query latest)

3. Only read-only queries are allowed
   ✓ SELECT, aggregate functions
   ✗ INSERT, UPDATE, DELETE, DROP

4. Use version parameter for time travel
   query at version 4: Before Day 5 corruption
   query at latest: After Day 5 corruption
   query silver_corrected: After recovery

5. Query performance
   - Add LIMIT to large result sets
   - Filter by day column for large tables
   - Use DISTINCT sparingly

6. Compare versions to track changes
   - Query same SQL at different versions
   - Note the row count differences
   - Verify recovery worked
""")
    
    print("\nFor more examples, check the React UI at http://localhost:5000")


if __name__ == "__main__":
    main()
