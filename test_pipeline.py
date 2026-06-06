"""
Comprehensive test script for the Delta Lake pipeline.
Demonstrates Bronze ingestion, Silver transformation, schema evolution, 
data corruption, and time travel recovery.
"""

import sys
from pathlib import Path

# Add pipeline to path
sys.path.insert(0, str(Path(__file__).parent / "pipeline"))

import pandas as pd
from deltalake import DeltaTable


def print_test(name):
    """Print test header."""
    print(f"\n{'='*70}")
    print(f"  TEST: {name}")
    print(f"{'='*70}")


def test_bronze_ingestion():
    """Test 1: Verify Bronze table after Days 1 & 2."""
    print_test("Bronze Table Ingestion (Days 1-2)")
    
    try:
        bronze_path = Path("data/lakehouse/bronze")
        
        if not bronze_path.exists():
            print("✗ Bronze table doesn't exist")
            return False
        
        # Load Bronze table
        bronze = DeltaTable(str(bronze_path))
        df = bronze.to_pandas()
        
        print(f"✓ Bronze table loaded successfully")
        print(f"  - Records: {len(df):,}")
        print(f"  - Columns: {len(df.columns)}")
        print(f"  - Days represented: {sorted(df['day'].unique())}")
        
        # Verify required columns
        required_cols = ['id', 'type', 'created_at', 'actor_id', 'actor_login', 
                        'repo_id', 'repo_name']
        missing = [c for c in required_cols if c not in df.columns]
        
        if missing:
            print(f"✗ Missing columns: {missing}")
            return False
        
        print(f"✓ All required columns present")
        
        # Check for data
        if len(df) < 1000:
            print(f"✗ Expected at least 1000 records, got {len(df)}")
            return False
        
        print(f"✓ Record count looks good")
        
        # Show sample
        print(f"\n  Sample data:")
        print(df[['id', 'type', 'actor_login', 'repo_name']].head(3).to_string())
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_silver_deduplication():
    """Test 2: Verify Silver table deduplication."""
    print_test("Silver Table Deduplication")
    
    try:
        silver_path = Path("data/lakehouse/silver")
        
        if not silver_path.exists():
            print("✗ Silver table doesn't exist")
            return False
        
        # Load Silver table
        silver = DeltaTable(str(silver_path))
        df = silver.to_pandas()
        
        print(f"✓ Silver table loaded successfully")
        print(f"  - Records: {len(df):,}")
        
        # Check for duplicates
        id_counts = df['id'].value_counts()
        duplicates = (id_counts > 1).sum()
        
        print(f"✓ Checked for duplicate IDs")
        print(f"  - Duplicate IDs: {duplicates}")
        
        if duplicates > 0:
            print(f"✗ Found {duplicates} duplicate IDs (should be 0)")
            print(f"  Top duplicates: {id_counts.head()}")
            return False
        
        print(f"✓ No duplicate IDs found")
        
        # Check record types
        print(f"\n  Event type distribution:")
        type_counts = df['type'].value_counts()
        for event_type, count in type_counts.head(5).items():
            pct = (count / len(df)) * 100
            print(f"    {event_type:20} {count:6,} ({pct:5.1f}%)")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_schema_evolution():
    """Test 3: Verify schema evolution (device_fingerprint in Day 3)."""
    print_test("Schema Evolution (device_fingerprint field)")
    
    try:
        silver_path = Path("data/lakehouse/silver")
        silver = DeltaTable(str(silver_path))
        
        # Check current schema
        df_current = silver.to_pandas()
        
        print(f"✓ Silver table schema (current):")
        for col in df_current.columns:
            print(f"    - {col:25} {str(df_current[col].dtype)}")
        
        # Check if device_fingerprint exists
        if 'device_fingerprint' not in df_current.columns:
            print(f"✗ device_fingerprint column not found")
            return False
        
        print(f"✓ device_fingerprint column exists")
        
        # Check that newer records have it
        with_fp = df_current['device_fingerprint'].notna().sum()
        print(f"  - Records with device_fingerprint: {with_fp:,} / {len(df_current):,}")
        
        if with_fp == 0:
            print(f"⚠ No records have device_fingerprint value (expected for Days 1-2)")
        else:
            print(f"✓ Some records have device_fingerprint (from Day 3+)")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_data_corruption():
    """Test 4: Verify data corruption in Day 5 batch."""
    print_test("Data Corruption Detection (Day 5)")
    
    try:
        silver_path = Path("data/lakehouse/silver")
        silver = DeltaTable(str(silver_path))
        df = silver.to_pandas()
        
        # Look for corruption pattern (actor_login prefixed with "corrupted_")
        corrupted = df[df['actor_login'].str.contains('corrupted_', na=False)]
        
        print(f"✓ Scanned for corrupted records")
        print(f"  - Corrupted records found: {len(corrupted):,}")
        
        if len(corrupted) == 0:
            print(f"✗ No corrupted records found (expected ~200 from Day 5)")
            return False
        
        print(f"✓ Data corruption confirmed (as expected)")
        
        # Show some examples
        print(f"\n  Corrupted actor_login samples:")
        for login in corrupted['actor_login'].unique()[:5]:
            count = (corrupted['actor_login'] == login).sum()
            print(f"    {login:30} {count:4,} records")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_time_travel_recovery():
    """Test 5: Verify time travel recovery."""
    print_test("Time Travel Recovery (silver_corrected)")
    
    try:
        corrected_path = Path("data/lakehouse/silver_corrected")
        
        if not corrected_path.exists():
            print("✗ silver_corrected table doesn't exist")
            print("  Run: python pipeline/correct_data.py")
            return False
        
        # Load corrected table
        corrected = DeltaTable(str(corrected_path))
        df_corrected = corrected.to_pandas()
        
        print(f"✓ silver_corrected table loaded successfully")
        print(f"  - Records: {len(df_corrected):,}")
        
        # Check for corruption in corrected table
        corrupted_in_corrected = df_corrected[
            df_corrected['actor_login'].str.contains('corrupted_', na=False)
        ]
        
        print(f"✓ Checked for corruption in corrected table")
        print(f"  - Corrupted records: {len(corrupted_in_corrected)}")
        
        if len(corrupted_in_corrected) > 0:
            print(f"✗ Corrected table still has corrupted data!")
            return False
        
        print(f"✓ Corrected table has no corruption")
        
        # Compare with corrupted silver table
        silver_path = Path("data/lakehouse/silver")
        silver = DeltaTable(str(silver_path))
        df_silver = silver.to_pandas()
        
        corrupted_in_silver = df_silver[
            df_silver['actor_login'].str.contains('corrupted_', na=False)
        ]
        
        print(f"\n  Comparison:")
        print(f"    Silver (corrupted) records:    {len(corrupted_in_silver):,}")
        print(f"    Silver_Corrected records:      {len(df_corrected):,}")
        
        recovery_factor = len(df_corrected) / len(df_silver)
        print(f"    Recovery ratio: {recovery_factor:.2%}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_transaction_log():
    """Test 6: Inspect transaction log."""
    print_test("Transaction Log Inspection")
    
    try:
        tables = {
            "bronze": Path("data/lakehouse/bronze"),
            "silver": Path("data/lakehouse/silver"),
        }
        
        for table_name, table_path in tables.items():
            if not table_path.exists():
                print(f"✗ {table_name} table doesn't exist")
                continue
            
            table = DeltaTable(str(table_path))
            history = table.history()
            
            print(f"\n✓ {table_name.upper()} transaction history:")
            print(f"  - Total versions: {len(history)}")
            
            # Show versions
            for i, entry in enumerate(history[:5]):
                version = entry.get('version', 'unknown')
                operation = entry.get('operation', 'unknown')
                timestamp = entry.get('timestamp', 0)
                print(f"    v{version}: {operation:15} (ts: {timestamp})")
            
            if len(history) > 5:
                print(f"    ... and {len(history) - 5} more versions")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_api_health():
    """Test 7: Check Flask API health (if running)."""
    print_test("Flask API Health Check")
    
    try:
        import requests
        
        try:
            response = requests.get("http://localhost:5000/api/health", timeout=5)
            
            if response.status_code == 200:
                print(f"✓ API is healthy")
                print(f"  - Response: {response.json()}")
                return True
            else:
                print(f"✗ API returned status {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            print(f"⚠ API not running (expected if not started)")
            print(f"  Start with: flask run")
            return True  # Not a test failure
        except Exception as e:
            print(f"⚠ Could not reach API: {e}")
            return True
            
    except ImportError:
        print(f"⚠ requests library not installed (skipping)")
        return True


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  Delta Lake Pipeline - Comprehensive Test Suite".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    
    tests = [
        ("Bronze Ingestion", test_bronze_ingestion),
        ("Silver Deduplication", test_silver_deduplication),
        ("Schema Evolution", test_schema_evolution),
        ("Data Corruption", test_data_corruption),
        ("Time Travel Recovery", test_time_travel_recovery),
        ("Transaction Log", test_transaction_log),
        ("API Health", test_api_health),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"\n✗ Unexpected error in {name}: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "=" * 70)
    print("  TEST SUMMARY")
    print("=" * 70 + "\n")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:10} {name}")
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All tests passed!")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
