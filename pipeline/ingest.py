"""Main ingestion pipeline for Bronze and Silver tables."""
import argparse
import gzip
import json
import logging
from pathlib import Path
from typing import List

import pandas as pd
from pydantic import ValidationError
from deltalake import write_deltalake, DeltaTable

from models import GitHubEvent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Define paths
BASE_DIR = Path(__file__).parent.parent
DATA_SOURCE_DIR = BASE_DIR / "data" / "source"
LAKEHOUSE_DIR = BASE_DIR / "data" / "lakehouse"
BRONZE_DIR = LAKEHOUSE_DIR / "bronze"
SILVER_DIR = LAKEHOUSE_DIR / "silver"


def read_gzipped_json_file(filepath: Path) -> List[dict]:
    """Read a gzipped JSON file line by line."""
    records = []
    try:
        with gzip.open(filepath, "rt", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse JSON at line {line_num}: {e}")
    except Exception as e:
        logger.error(f"Error reading file {filepath}: {e}")
    
    return records


def validate_and_transform_records(records: List[dict], day: int) -> pd.DataFrame:
    """Validate records using Pydantic and convert to DataFrame."""
    valid_records = []
    
    for record in records:
        try:
            # Validate using Pydantic
            event = GitHubEvent(**record)
            # Convert to dict for DataFrame
            event_dict = event.dict()
            
            # Flatten nested objects for easier querying
            if isinstance(event.actor, dict):
                event_dict["actor_id"] = event.actor.get("id")
                event_dict["actor_login"] = event.actor.get("login")
            else:
                event_dict["actor_id"] = event.actor.id
                event_dict["actor_login"] = event.actor.login
            
            if isinstance(event.repo, dict):
                event_dict["repo_id"] = event.repo.get("id")
                event_dict["repo_name"] = event.repo.get("name")
            else:
                event_dict["repo_id"] = event.repo.id
                event_dict["repo_name"] = event.repo.name
            
            # Keep simplified structure for clarity
            event_dict = {
                "id": event_dict["id"],
                "type": event_dict["type"],
                "created_at": event_dict["created_at"],
                "actor_id": event_dict["actor_id"],
                "actor_login": event_dict["actor_login"],
                "repo_id": event_dict["repo_id"],
                "repo_name": event_dict["repo_name"],
                "public": event_dict.get("public"),
                "device_fingerprint": event_dict.get("device_fingerprint"),
                "day": day
            }
            
            # Simulate data corruption for Day 5
            if day == 5:
                # Intentionally corrupt the actor_login field
                event_dict["actor_login"] = f"corrupted_{event_dict['actor_login']}"
            
            valid_records.append(event_dict)
            
        except ValidationError as e:
            logger.warning(f"Validation error for record: {e}")
        except Exception as e:
            logger.warning(f"Error processing record: {e}")
    
    if not valid_records:
        logger.warning(f"No valid records found for day {day}")
        return pd.DataFrame()
    
    return pd.DataFrame(valid_records)


def ingest_bronze(day: int) -> int:
    """Ingest raw data into Bronze table."""
    source_file = DATA_SOURCE_DIR / f"day_{day}.json.gz"
    
    if not source_file.exists():
        logger.error(f"Source file not found: {source_file}")
        return 0
    
    logger.info(f"Reading source file: {source_file}")
    records = read_gzipped_json_file(source_file)
    logger.info(f"Read {len(records)} records from {source_file}")
    
    # Validate and transform records
    df = validate_and_transform_records(records, day)
    
    if df.empty:
        logger.warning(f"No valid records to ingest for day {day}")
        return 0
    
    logger.info(f"Validated {len(df)} records for Bronze ingestion")
    
    # Write to Bronze table
    try:
        # Use schema_mode='merge' to handle schema evolution
        write_deltalake(
            str(BRONZE_DIR),
            df,
            mode="append",
            schema_mode="merge"
        )
        logger.info(f"Successfully wrote {len(df)} records to Bronze table")
        return len(df)
    except Exception as e:
        logger.error(f"Error writing to Bronze table: {e}")
        return 0


def transform_silver() -> int:
    """Transform Bronze data into Silver table with deduplication."""
    try:
        # Read entire Bronze table
        bronze_table = DeltaTable(str(BRONZE_DIR))
        bronze_df = bronze_table.to_pandas()
        
        logger.info(f"Read {len(bronze_df)} records from Bronze table")
        
        if bronze_df.empty:
            logger.warning("Bronze table is empty, skipping Silver transformation")
            return 0
        
        # Deduplication: keep the last occurrence of each id
        df_deduplicated = bronze_df.drop_duplicates(subset=["id"], keep="last")
        logger.info(f"After deduplication: {len(df_deduplicated)} records")
        
        # Ensure timestamps are proper type
        df_deduplicated["created_at"] = pd.to_datetime(df_deduplicated["created_at"])
        
        # Read existing Silver table if it exists
        silver_path = str(SILVER_DIR)
        if SILVER_DIR.exists():
            silver_table = DeltaTable(silver_path)
            silver_df = silver_table.to_pandas()
            
            # Combine and deduplicate
            combined_df = pd.concat([silver_df, df_deduplicated], ignore_index=True)
            combined_df = combined_df.drop_duplicates(subset=["id"], keep="last")
            logger.info(f"After merging with existing Silver: {len(combined_df)} records")
        else:
            combined_df = df_deduplicated
        
        # Write to Silver table with overwrite (simulating MERGE)
        write_deltalake(
            silver_path,
            combined_df,
            mode="overwrite",
            schema_mode="merge"
        )
        logger.info(f"Successfully wrote {len(combined_df)} records to Silver table")
        return len(combined_df)
        
    except Exception as e:
        logger.error(f"Error during Silver transformation: {e}")
        return 0


def main():
    """Main ingestion pipeline."""
    parser = argparse.ArgumentParser(description="Ingest GitHub event data")
    parser.add_argument(
        "--day",
        type=int,
        required=True,
        choices=[1, 2, 3, 4, 5],
        help="Day to ingest (1-5)"
    )
    
    args = parser.parse_args()
    day = args.day
    
    logger.info(f"Starting ingestion pipeline for Day {day}")
    
    # Step 1: Ingest into Bronze
    bronze_count = ingest_bronze(day)
    
    if bronze_count > 0:
        # Step 2: Transform to Silver
        silver_count = transform_silver()
        logger.info(f"Day {day} complete. Bronze: {bronze_count}, Silver: {silver_count}")
    else:
        logger.warning(f"Day {day} ingestion failed or produced no records")


if __name__ == "__main__":
    main()
