# Delta Lake Medallion Architecture Pipeline

A comprehensive data engineering project demonstrating modern data lakehouse principles using Delta Lake. Build a robust, multi-stage data ingestion pipeline with ACID transactions, schema evolution, time travel, and a web-based explorer.

## 📋 Project Overview

This project implements a **Medallion Architecture** (Bronze → Silver → Gold layers) using Delta Lake, showcasing:

- ✅ **ACID Transactions** on object storage
- ✅ **Schema Evolution** without data loss
- ✅ **Time Travel** for data recovery
- ✅ **Deduplication** and data quality
- ✅ **Web-based Explorer** for querying
- ✅ **Complete Dockerization**

### Architecture Diagram

```
GitHub Archive Data (5 days)
          ↓
    [Ingestion Pipeline]
          ↓
    Bronze Table (Raw data)
          ↓
    Silver Table (Cleansed & transformed)
          ↓
    [Time Travel Recovery]
          ↓
Silver_Corrected (Recovered from bad batch)
          ↓
[Flask API] ←→ [React UI] (Lakehouse Explorer)
```

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose** (recommended for easy setup)
- OR **Python 3.9+, Node.js 16+** (for local development)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
cd delta-medallion-pipeline

# Generate sample data
python generate_sample_data.py

# Build and start services
docker-compose up --build

# In another terminal, run the pipeline
# (Configure with local Python)
python pipeline/ingest.py --day 1
python pipeline/ingest.py --day 2
python pipeline/ingest.py --day 3
python pipeline/ingest.py --day 4
python pipeline/ingest.py --day 5

# Recover from bad batch
python pipeline/correct_data.py

# Access the UI
# Open http://localhost:5000 in your browser
```

### Option 2: Local Development

#### 1. Set up Python environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Generate sample data

```bash
python generate_sample_data.py
```

#### 3. Run the ingestion pipeline

```bash
# Process days 1-5
for day in {1..5}; do
    python pipeline/ingest.py --day $day
done
```

#### 4. Recover from bad batch

```bash
python pipeline/correct_data.py
```

#### 5. Set up React UI

```bash
# In another terminal
cd explorer/ui
npm install
npm start
```

#### 6. Start Flask API

```bash
# In another terminal
flask run
```

The UI will be at `http://localhost:3000` and the API at `http://localhost:5000`.

## 📁 Project Structure

```
delta-medallion-pipeline/
├── data/
│   ├── source/              # Input JSON files (day_1.json.gz, etc.)
│   └── lakehouse/           # Delta tables (bronze, silver, etc.)
│       ├── bronze/
│       ├── silver/
│       └── silver_corrected/
├── pipeline/
│   ├── __init__.py
│   ├── models.py            # Pydantic schema definitions
│   ├── ingest.py            # Main ingestion script
│   └── correct_data.py      # Time travel recovery script
├── explorer/
│   ├── api/
│   │   └── app.py           # Flask API server
│   └── ui/
│       ├── public/
│       ├── src/
│       │   ├── App.js
│       │   ├── components/  # React components
│       │   └── index.js
│       └── package.json
├── docs/
│   └── transaction_log_analysis.md  # Deep dive into Delta Lake
├── Dockerfile               # Container image definition
├── docker-compose.yml       # Orchestration
├── requirements.txt         # Python dependencies
├── generate_sample_data.py  # Sample data generator
├── .env.example             # Environment variables
└── README.md               # This file
```

## 🔧 Core Components

### 1. Ingestion Pipeline (`pipeline/ingest.py`)

Reads gzipped JSON files, validates with Pydantic, and writes to Delta tables.

```bash
python pipeline/ingest.py --day 1
python pipeline/ingest.py --day 2
python pipeline/ingest.py --day 3
python pipeline/ingest.py --day 4
python pipeline/ingest.py --day 5
```

**What it does:**

- **Bronze Ingestion**: Raw data → Parquet + Delta log
- **Silver Transformation**: Deduplication, type normalization, cleansing
- **Schema Evolution** (Day 3): Adds `device_fingerprint` column safely
- **Data Corruption** (Day 5): Intentionally corrupts actor_login to demonstrate recovery

### 2. Data Recovery (`pipeline/correct_data.py`)

Recovers from bad batches using Delta Lake's time travel feature.

```bash
python pipeline/correct_data.py
```

**What it does:**

- Loads the Silver table at version N-1 (clean state)
- Loads correct Day 5 data from Bronze
- Combines and deduplicates
- Writes to `silver_corrected` table

### 3. Flask API (`explorer/api/app.py`)

RESTful API for exploring Delta tables with time travel.

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/tables/<table>/versions` | List table versions |
| GET | `/api/tables/<table>/versions/<id>` | Get version metadata (schema, row count) |
| POST | `/api/tables/<table>/query` | Execute read-only SQL queries |

**Example requests:**

```bash
# List versions
curl http://localhost:5000/api/tables/silver/versions

# Get metadata for version 2
curl http://localhost:5000/api/tables/silver/versions/2

# Execute query
curl -X POST http://localhost:5000/api/tables/silver/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "SELECT type, COUNT(*) FROM table GROUP BY type",
    "version": 2
  }'
```

### 4. React UI (`explorer/ui/`)

Interactive web interface for exploring the lakehouse.

**Features:**

- 📊 Table selector (Bronze, Silver, Silver_Corrected)
- 📅 Version history with timestamps
- 📈 Metadata display (row count, schema)
- 🔍 SQL query executor with syntax highlighting
- 📋 Results in formatted tables

**Access at:** `http://localhost:5000`

## 🧪 Testing the Complete Workflow

### Step 1: Generate Sample Data

```bash
python generate_sample_data.py
```

Expected output:
```
Generating data for day 1...
  ✓ Created data/source/day_1.json.gz with 1000 events
Generating data for day 2...
  ✓ Created data/source/day_2.json.gz with 1000 events
Generating data for day 3...
  ✓ Created data/source/day_3.json.gz with 1000 events
Generating data for day 4...
  ✓ Created data/source/day_4.json.gz with 1000 events
Generating data for day 5...
  ✓ Created data/source/day_5.json.gz with 1000 events

✓ Sample data generation complete!
```

### Step 2: Ingest Days 1 & 2 (Bronze Layer)

```bash
python pipeline/ingest.py --day 1
python pipeline/ingest.py --day 2
```

**Verification:**

```bash
# Check Bronze table exists
python -c "
from deltalake import DeltaTable
import pandas as pd

table = DeltaTable('data/lakehouse/bronze')
df = table.to_pandas()
print(f'Bronze table: {len(df)} records')
print(f'Columns: {list(df.columns)}')
"
```

Expected:
```
Bronze table: 2000 records
Columns: ['id', 'type', 'created_at', 'actor_id', 'actor_login', 'repo_id', 'repo_name', 'public', 'device_fingerprint', 'day']
```

### Step 3: Verify Silver Table (Transformation)

```bash
python -c "
from deltalake import DeltaTable

# Check for deduplication
silver_table = DeltaTable('data/lakehouse/silver')
df = silver_table.to_pandas()

# Count duplicates
duplicates = df.groupby('id').size()
num_duplicates = (duplicates > 1).sum()

print(f'Silver table: {len(df)} records')
print(f'Duplicate IDs: {num_duplicates}')
"
```

Expected:
```
Silver table: 2000 records
Duplicate IDs: 0
```

### Step 4: Ingest Day 3 (Schema Evolution)

```bash
python pipeline/ingest.py --day 3
```

**Verification:**

```python
from deltalake import DeltaTable

silver_table = DeltaTable('data/lakehouse/silver')
df = silver_table.to_pandas()

# Check device_fingerprint column exists
print('device_fingerprint' in df.columns)  # True

# Check version 2 (before Day 3) doesn't have it
versioned = silver_table.load_as_version(2)
old_df = versioned.to_pandas()
print('device_fingerprint' in old_df.columns)  # False
```

### Step 5: Ingest Days 4 & 5 (Including Bad Batch)

```bash
python pipeline/ingest.py --day 4
python pipeline/ingest.py --day 5
```

**Verification - Data is corrupted:**

```python
from deltalake import DeltaTable

silver_table = DeltaTable('data/lakehouse/silver')
df = silver_table.to_pandas()

# Check for corruption (actor_login starts with "corrupted_")
corrupted = df[df['actor_login'].str.startswith('corrupted_', na=False)]
print(f'Corrupted records: {len(corrupted)}')
```

### Step 6: Time Travel Recovery

```bash
python pipeline/correct_data.py
```

**Verification:**

```python
from deltalake import DeltaTable

# Compare versions
silver = DeltaTable('data/lakehouse/silver')
corrected = DeltaTable('data/lakehouse/silver_corrected')

silver_df = silver.to_pandas()
corrected_df = corrected.to_pandas()

# Check corrected table has no corruption
corrupted_in_corrected = corrected_df[corrected_df['actor_login'].str.startswith('corrupted_', na=False)]
print(f'Corrupted records in corrected table: {len(corrupted_in_corrected)}')  # 0

# Check row counts
print(f'Silver table (with corruption): {len(silver_df)} records')
print(f'Corrected table: {len(corrected_df)} records')
```

## 📊 Exploring Data with the UI

### Start the Services

```bash
# Option 1: Docker (all-in-one)
docker-compose up --build

# Option 2: Separate services
# Terminal 1: Flask API
flask run  # http://localhost:5000

# Terminal 2: React development server
cd explorer/ui && npm start  # http://localhost:3000
```

### Use the UI

1. **Select a table** (Bronze, Silver, or Silver_Corrected)
2. **View versions** in the sidebar
3. **Select a version** to see metadata
4. **Write SQL queries** in the editor:
   ```sql
   SELECT type, COUNT(*) as event_count
   FROM table
   GROUP BY type
   ORDER BY event_count DESC
   ```
5. **View results** in the results panel

## 🔐 Docker Deployment

### Build and Run

```bash
# Build image
docker-compose build

# Start services
docker-compose up -d

# Check health
curl http://localhost:5000/api/health

# View logs
docker-compose logs -f explorer

# Stop services
docker-compose down
```

### Volume Mounting

The `data/` directory is mounted into the container, so:

- Run ingestion on the host
- Data is automatically available in the container
- Both host and container can access the same Delta tables

## 📈 Verification Checklist

After completing all steps, verify:

- [ ] `data/lakehouse/bronze/_delta_log/` exists with 5+ commit files
- [ ] `data/lakehouse/silver/_delta_log/` exists with 5+ commit files
- [ ] `data/lakehouse/silver_corrected/_delta_log/` exists
- [ ] Bronze table has 5000+ records (5 days × ~1000 events)
- [ ] Silver table has no duplicate IDs
- [ ] Silver_Corrected table has clean data (no "corrupted_" prefixes)
- [ ] Flask API returns 200 on `/api/health`
- [ ] React UI loads at `http://localhost:5000`
- [ ] Can query tables and view results in UI

## 🎓 Learning Outcomes

By completing this project, you'll understand:

1. **Delta Lake Fundamentals**
   - How transaction logs enable ACID
   - Optimistic concurrency control
   - Schema enforcement and evolution

2. **Data Engineering Patterns**
   - Medallion architecture
   - Deduplication and idempotency
   - Error recovery with time travel

3. **Modern Data Stack**
   - Python data processing (Pandas, Pydantic)
   - Query engines (DuckDB)
   - Web services (Flask, React)
   - Containerization (Docker)

4. **Production Skills**
   - Data pipeline development
   - Error handling and logging
   - API design
   - Data exploration tools

## 📚 Deep Dive: Transaction Log Analysis

See [docs/transaction_log_analysis.md](docs/transaction_log_analysis.md) for a comprehensive explanation of:

- Delta Lake transaction log structure
- How ACID transactions work on object storage
- Optimistic concurrency control protocol
- Real-world implications and use cases

## 🐛 Troubleshooting

### Issue: Import errors for deltalake, duckdb, etc.

```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Issue: Data directory not found in Docker container

```bash
# Ensure data directory exists
mkdir -p data/source data/lakehouse

# Verify volume mount in docker-compose.yml
docker volume ls
```

### Issue: Flask API returns 500 error

```bash
# Check logs
docker-compose logs explorer

# Verify data/lakehouse exists
ls -la data/lakehouse/
```

### Issue: React UI shows "Cannot GET /"

- If running separately, make sure Flask is serving static files
- The Docker image automatically copies the React build to Flask's static directory

### Issue: Queries return no results

- Verify table exists: `curl http://localhost:5000/api/tables/silver/versions`
- Check version is valid
- Try a simpler query: `SELECT COUNT(*) FROM table`

## 🚀 Next Steps & Extensions

1. **Implement Gold Layer**: Add aggregation and dimensional modeling
2. **Streaming Ingestion**: Integrate with Kafka or similar
3. **Advanced Recovery**: Implement GDPR-style deletions with time travel
4. **Performance Optimization**: Add partitioning and Z-ordering
5. **Quality Monitoring**: Implement data quality checks and alerting
6. **Authentication**: Add API authentication and role-based access

## 📄 Environment Variables

See `.env.example` for all available configuration:

```bash
cp .env.example .env
# Edit .env with your settings
```

**Key variables:**

- `FLASK_APP`: Flask application module
- `FLASK_ENV`: development or production
- `FLASK_PORT`: Port for API server (default 5000)
- `DATA_SOURCE_DIR`: Path to input JSON files
- `LAKEHOUSE_DIR`: Path to Delta tables

## 📞 Support & Resources

- [Delta Lake Documentation](https://delta.io/)
- [Delta-RS Python Library](https://github.com/delta-io/delta-rs)
- [DuckDB SQL Engine](https://duckdb.org/)
- [Flask Web Framework](https://flask.palletsprojects.com/)
- [React Documentation](https://react.dev/)

## 📝 License

This project is provided as an educational resource. Use and modify freely.

---

**Built with ❤️ for modern data engineers**
