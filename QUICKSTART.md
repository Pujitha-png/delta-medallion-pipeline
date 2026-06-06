# Quick Start Guide - 5 Minutes to Running

Get the Delta Lake pipeline running in just a few minutes!

## Prerequisites

- Python 3.9+ (or Docker)
- Node.js 16+ (for React UI, or skip if using Docker)

## Fastest Path: Docker

```bash
# 1. Generate sample data
python generate_sample_data.py

# 2. Start services
docker-compose up --build

# 3. In another terminal, run ingestion (in order)
python pipeline/ingest.py --day 1
python pipeline/ingest.py --day 2
python pipeline/ingest.py --day 3
python pipeline/ingest.py --day 4
python pipeline/ingest.py --day 5

# 4. Recover from bad batch
python pipeline/correct_data.py

# 5. Open browser
# Visit http://localhost:5000
```

Done! You now have:
- ✅ Bronze table with raw data
- ✅ Silver table with clean data
- ✅ Device_fingerprint field (schema evolution)
- ✅ Data corruption (Day 5)
- ✅ Silver_corrected table (time travel recovery)
- ✅ Web UI to explore everything

## Local Development Path

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate sample data
python generate_sample_data.py

# 4. In terminal 1: Run ingestion
python pipeline/ingest.py --day 1
python pipeline/ingest.py --day 2
python pipeline/ingest.py --day 3
python pipeline/ingest.py --day 4
python pipeline/ingest.py --day 5

# 5. Recover from bad batch
python pipeline/correct_data.py

# 6. In terminal 2: Start Flask API
export FLASK_APP=explorer/api/app.py
flask run

# 7. In terminal 3: Start React UI
cd explorer/ui
npm install
npm start

# 8. Open browser
# Visit http://localhost:3000 for React UI
# Or http://localhost:5000 for Flask API
```

## Verify Everything Works

Run the test suite:

```bash
# Make sure all ingestion and recovery completed first
python test_pipeline.py
```

You should see all tests passing:

```
✓ PASS Bronze Ingestion
✓ PASS Silver Deduplication
✓ PASS Schema Evolution
✓ PASS Data Corruption
✓ PASS Time Travel Recovery
✓ PASS Transaction Log
✓ PASS API Health
```

## Test the API

```bash
# In another terminal, test the API
curl http://localhost:5000/api/health

# List versions
curl http://localhost:5000/api/tables/silver/versions

# Query the data
curl -X POST http://localhost:5000/api/tables/silver/query \
  -H "Content-Type: application/json" \
  -d '{"query":"SELECT type, COUNT(*) FROM table GROUP BY type LIMIT 5"}'
```

## Explore in UI

1. Open http://localhost:5000
2. Select "silver" table
3. Click on a version to see schema
4. Write a query like:
   ```sql
   SELECT type, COUNT(*) FROM table GROUP BY type ORDER BY COUNT(*) DESC
   ```
5. Click "Execute Query" to see results

## Next Steps

- See [README.md](README.md) for complete documentation
- See [docs/transaction_log_analysis.md](docs/transaction_log_analysis.md) for deep dive into Delta Lake
- See [api_examples.py](api_examples.py) for more API examples

## Troubleshooting

### "ModuleNotFoundError: No module named 'deltalake'"

```bash
pip install deltalake duckdb flask flask-cors pydantic pandas
```

### "Cannot connect to Docker daemon"

Ensure Docker is running. On Windows, start Docker Desktop.

### React UI shows "Proxy error"

The Flask API isn't running. Start it in another terminal:

```bash
flask run
```

### Tables not found in UI

Make sure ingestion completed. Check:

```bash
ls -la data/lakehouse/
```

You should see `bronze/`, `silver/`, and `silver_corrected/` directories.

### Queries return no results

Verify table exists and has data:

```bash
curl http://localhost:5000/api/tables/silver/versions
```

Should return an array with version objects.

## What You've Learned

By completing this quick start, you've implemented:

- ✅ **ACID Transactions** - Delta Lake's transaction log ensures reliability
- ✅ **Medallion Architecture** - Bronze (raw) → Silver (clean)
- ✅ **Schema Evolution** - Adding fields safely without breaking pipelines
- ✅ **Data Recovery** - Using time travel to recover from bad batches
- ✅ **Query Engines** - DuckDB for ad-hoc SQL queries
- ✅ **Web Interfaces** - Flask API + React UI for data exploration
- ✅ **Containerization** - Docker for easy deployment

## Estimated Timings

- Setup: 2 min
- Sample data generation: 1 min
- Data ingestion (5 days): 2 min
- Time travel recovery: 30 sec
- UI exploration: 5+ min

**Total: ~11 minutes to fully understand the project**

---

**Next:** Dive into [README.md](README.md) for advanced topics and detailed explanations.
