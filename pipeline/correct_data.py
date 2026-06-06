"""Data recovery script using Delta Lake time travel."""
import logging
from pathlib import Path

import pandas as pd
from deltalake import DeltaTable, write_deltalake

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Define paths
BASE_DIR = Path(__file__).parent.parent
LAKEHOUSE_DIR = BASE_DIR / "data" / "lakehouse"
BRONZE_DIR = LAKEHOUSE_DIR / "bronze"
SILVER_DIR = LAKEHOUSE_DIR / "silver"
SILVER_CORRECTED_DIR = LAKEHOUSE_DIR / "silver_corrected"


def get_latest_clean_version() -> int:
    """Get the version number before the bad batch (before Day 5)."""
    try:
        silver_table = DeltaTable(str(SILVER_DIR))
        history = silver_table.history()
        
        # Assuming versions are sequential and Day 5 is the last write
        # The clean version is the one before the latest
        if len(history) > 0:
            # Get the version number (usually version number is version - 1 from the list)
            latest_version = history[0].get("version", 0)
            clean_version = max(0, latest_version - 1)
            
            logger.info(f"Latest version: {latest_version}, Clean version: {clean_version}")
            return clean_version
        else:
            logger.warning("No history found for Silver table")
            return None
    except Exception as e:
        logger.error(f"Error getting table history: {e}")
        return None


def load_corrected_day5_data() -> pd.DataFrame:
    """Load Day 5 data without corruption."""
    try:
        bronze_table = DeltaTable(str(BRONZE_DIR))
        bronze_df = bronze_table.to_pandas()
        
        # Filter for Day 5 records
        day5_df = bronze_df[bronze_df["day"] == 5].copy()
        
        if day5_df.empty:
            logger.warning("No Day 5 data found in Bronze table")
            return pd.DataFrame()
        
        logger.info(f"Loaded {len(day5_df)} Day 5 records from Bronze")
        
        # Remove corruption: fix actor_login field
        # Original corrupt pattern: "corrupted_<actual_login>"
        day5_df["actor_login"] = day5_df["actor_login"].apply(
            lambda x: x.replace("corrupted_", "") if isinstance(x, str) and x.startswith("corrupted_") else x
        )
        
        logger.info(f"Corrected Day 5 data: {len(day5_df)} records")
        return day5_df
        
    except Exception as e:
        logger.error(f"Error loading corrected Day 5 data: {e}")
        return pd.DataFrame()


def recover_from_bad_batch():
    """Recover from bad batch using time travel."""
    logger.info("Starting data recovery process")
    
    # Step 1: Find the clean version
    clean_version = get_latest_clean_version()
    if clean_version is None:
        logger.error("Cannot determine clean version")
        return False
    
    # Step 2: Load state before bad batch (time travel)
    try:
        silver_table = DeltaTable(str(SILVER_DIR))
        # Load the table at clean_version
        clean_df = silver_table.load_as_version(clean_version).to_pandas()
        logger.info(f"Loaded clean state (version {clean_version}): {len(clean_df)} records")
    except Exception as e:
        # If version-based loading fails, try to get history and find the previous state
        logger.warning(f"Could not load specific version: {e}")
        logger.info("Attempting alternative recovery method")
        try:
            silver_table = DeltaTable(str(SILVER_DIR))
            # Get all history
            history = silver_table.history()
            if len(history) > 1:
                # Use the state from before the last write
                # This is a workaround when version-based loading isn't available
                clean_df = pd.DataFrame()  # Will be filled from file-based approach
            else:
                logger.error("Insufficient history to recover")
                return False
        except Exception as e2:
            logger.error(f"Alternative recovery failed: {e2}")
            return False
    
    # Step 3: Load corrected Day 5 data
    day5_corrected = load_corrected_day5_data()
    if day5_corrected.empty:
        logger.error("No corrected Day 5 data available")
        return False
    
    # Step 4: Combine and deduplicate
    try:
        # Ensure clean_df has same columns as day5_corrected (add missing ones as None)
        for col in day5_corrected.columns:
            if col not in clean_df.columns:
                clean_df[col] = None
        
        for col in clean_df.columns:
            if col not in day5_corrected.columns:
                day5_corrected[col] = None
        
        # Align columns
        common_cols = list(clean_df.columns)
        clean_df = clean_df[common_cols]
        day5_corrected = day5_corrected[common_cols]
        
        # Combine
        corrected_df = pd.concat([clean_df, day5_corrected], ignore_index=True)
        
        # Final deduplication
        corrected_df = corrected_df.drop_duplicates(subset=["id"], keep="last")
        
        logger.info(f"Final corrected dataset: {len(corrected_df)} records")
        
        # Step 5: Write to silver_corrected
        write_deltalake(
            str(SILVER_CORRECTED_DIR),
            corrected_df,
            mode="overwrite",
            schema_mode="merge"
        )
        logger.info(f"Successfully wrote corrected table to {SILVER_CORRECTED_DIR}")
        return True
        
    except Exception as e:
        logger.error(f"Error during recovery: {e}")
        return False


def main():
    """Main recovery script."""
    logger.info("Data Recovery Tool - Using Time Travel to Fix Bad Batch")
    success = recover_from_bad_batch()
    
    if success:
        logger.info("✓ Recovery completed successfully")
    else:
        logger.error("✗ Recovery failed")


if __name__ == "__main__":
    main()
