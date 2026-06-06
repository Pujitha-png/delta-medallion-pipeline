# Delta Lake Medallion Pipeline - Project Index

## 📚 Documentation Files

Start here based on your needs:

### 🚀 **Getting Started**
- [QUICKSTART.md](QUICKSTART.md) - **5-minute setup guide** ⭐ START HERE
- [README.md](README.md) - Comprehensive documentation
- [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md) - Project overview

### 📖 **Deep Learning**
- [docs/transaction_log_analysis.md](docs/transaction_log_analysis.md) - Delta Lake internals & ACID
- [api_examples.py](api_examples.py) - API usage examples

### 🧪 **Testing & Verification**
- [verify_setup.py](verify_setup.py) - Pre-flight checks
- [test_pipeline.py](test_pipeline.py) - Full test suite

---

## 🗂️ Project Structure

```
delta-medallion-pipeline/
│
├── 📁 data/
│   ├── source/              ← Input JSON files (day_1.json.gz - day_5.json.gz)
│   └── lakehouse/           ← Delta tables (bronze, silver, silver_corrected)
│
├── 📁 pipeline/             ← Data Ingestion & Transformation
│   ├── __init__.py
│   ├── models.py            ← Pydantic schema definitions
│   ├── ingest.py            ← Main Bronze→Silver pipeline
│   └── correct_data.py      ← Time travel recovery script
│
├── 📁 explorer/
│   ├── api/
│   │   └── app.py           ← Flask REST API server
│   └── ui/
│       ├── public/
│       │   └── index.html
│       ├── src/
│       │   ├── App.js
│       │   ├── App.css
│       │   ├── index.js
│       │   ├── index.css
│       │   └── components/
│       │       ├── TableSelector.js
│       │       ├── VersionList.js
│       │       ├── VersionMetadata.js
│       │       └── QueryExecutor.js
│       └── package.json
│
├── 📁 docs/
│   └── transaction_log_analysis.md    ← Delta Lake deep dive
│
├── 🐳 Dockerfile                      ← Container image
├── 🐳 docker-compose.yml              ← Service orchestration
│
├── 📄 requirements.txt                ← Python dependencies
├── 📄 .env.example                    ← Environment config template
├── 📄 .gitignore
│
├── 🔧 generate_sample_data.py         ← Sample data generator
├── ✅ verify_setup.py                 ← Setup verification
├── 🧪 test_pipeline.py                ← Test suite
├── 📖 api_examples.py                 ← API usage examples
│
├── 📖 QUICKSTART.md                   ← 5-minute setup
├── 📖 README.md                       ← Full documentation
└── 📖 COMPLETION_SUMMARY.md           ← Project summary
```

---

## 🎯 Quick Navigation

### I want to...

#### **Get started immediately** (5 minutes)
→ Read [QUICKSTART.md](QUICKSTART.md)

#### **Understand the full system**
→ Read [README.md](README.md)

#### **Run setup verification**
→ Execute `python verify_setup.py`

#### **Run the full pipeline**
→ Execute the commands in QUICKSTART.md

#### **Test everything works**
→ Execute `python test_pipeline.py`

#### **Learn Delta Lake concepts**
→ Read [docs/transaction_log_analysis.md](docs/transaction_log_analysis.md)

#### **Use the API**
→ Read [api_examples.py](api_examples.py)

#### **Deploy with Docker**
→ Follow QUICKSTART.md Docker section

#### **Modify the code**
→ Start with `pipeline/models.py` → `pipeline/ingest.py` → `explorer/api/app.py`

#### **See a project summary**
→ Read [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md)

---

## 🚀 Recommended Reading Order

### For Data Engineers
1. QUICKSTART.md (hands-on immediately)
2. pipeline/models.py (understand schema)
3. pipeline/ingest.py (understand ingestion)
4. docs/transaction_log_analysis.md (understand Delta Lake)
5. README.md (complete reference)

### For Backend Developers
1. QUICKSTART.md (setup)
2. explorer/api/app.py (API implementation)
3. api_examples.py (usage patterns)
4. Dockerfile & docker-compose.yml (deployment)
5. README.md (full reference)

### For Frontend Developers
1. QUICKSTART.md (setup)
2. explorer/ui/src/App.js (entry point)
3. explorer/ui/src/components/ (components)
4. explorer/ui/src/index.css (styling)
5. README.md (full reference)

### For Data Scientists
1. QUICKSTART.md (hands-on)
2. test_pipeline.py (understand data)
3. pipeline/models.py (understand schema)
4. api_examples.py (query patterns)
5. docs/transaction_log_analysis.md (advanced concepts)

---

## 🔍 Key Components

### Data Pipeline (`pipeline/`)

| File | Purpose | Key Functions |
|------|---------|---------------|
| `models.py` | Pydantic schema | GitHubEvent, Actor, Repo |
| `ingest.py` | Bronze→Silver ETL | ingest_bronze(), transform_silver() |
| `correct_data.py` | Time travel recovery | recover_from_bad_batch() |

### Web Services (`explorer/`)

| Component | Purpose | Tech Stack |
|-----------|---------|-----------|
| `api/app.py` | REST API | Flask, DuckDB, delta-rs |
| `ui/` | Web UI | React, Axios, CSS3 |

### Configuration

| File | Purpose | Key Settings |
|------|---------|-------------|
| `requirements.txt` | Python deps | Flask, pandas, deltalake, duckdb |
| `.env.example` | Environment | FLASK_PORT, DATA dirs |
| `docker-compose.yml` | Orchestration | explorer service, volume mounts |

---

## 📊 Data Tables

### Bronze Table (`data/lakehouse/bronze/`)
- **Purpose**: Raw, unmodified data
- **Contents**: All GitHub events from Days 1-5
- **Schema**: id, type, created_at, actor_*, repo_*, public, device_fingerprint, day
- **Versions**: 5 (one per day ingestion)

### Silver Table (`data/lakehouse/silver/`)
- **Purpose**: Cleansed, deduplicated data
- **Contents**: Deduplicated events with clean types
- **Transformations**: Deduplication, timestamp normalization
- **Special**: Day 5 intentionally corrupted
- **Versions**: 5 (includes corruption)

### Silver_Corrected Table (`data/lakehouse/silver_corrected/`)
- **Purpose**: Recovered from bad batch using time travel
- **Contents**: Clean data + corrected Day 5
- **Recovery Method**: Load Silver v4 + fix Day 5
- **Versions**: 1 (final state)

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health` | Service health check |
| GET | `/api/tables/<table>/versions` | List transaction history |
| GET | `/api/tables/<table>/versions/<id>` | Get schema & row count |
| POST | `/api/tables/<table>/query` | Execute SQL queries |

---

## 🧪 Testing

### Pre-flight Checks
```bash
python verify_setup.py
```
Verifies: directories, files, dependencies, Docker, sample data

### Full Test Suite
```bash
python test_pipeline.py
```
Tests: Bronze, Silver, deduplication, schema evolution, corruption, recovery, logs, API

### Individual Tests
See `test_pipeline.py` for individual test functions

---

## 🚢 Deployment

### Docker (Recommended)
```bash
docker-compose up --build
```

### Local Development
```bash
flask run          # Terminal 1: API
cd explorer/ui && npm start  # Terminal 2: UI
```

---

## 📚 Resources

### Learning Materials
- **Delta Lake**: https://delta.io/
- **delta-rs**: https://github.com/delta-io/delta-rs
- **DuckDB**: https://duckdb.org/
- **Flask**: https://flask.palletsprojects.com/
- **React**: https://react.dev/

### Key Concepts
- Medallion Architecture
- ACID Transactions
- Time Travel
- Schema Evolution
- Optimistic Concurrency Control

---

## ✅ Verification Checklist

After setup, verify:

- [ ] Sample data generated: `ls data/source/day_*.json.gz`
- [ ] Bronze table created: `ls data/lakehouse/bronze/_delta_log/`
- [ ] Silver table created: `ls data/lakehouse/silver/_delta_log/`
- [ ] Recovery completed: `ls data/lakehouse/silver_corrected/_delta_log/`
- [ ] Tests pass: `python test_pipeline.py`
- [ ] API healthy: `curl http://localhost:5000/api/health`
- [ ] UI loads: `http://localhost:5000` or `http://localhost:3000`

---

## 🆘 Troubleshooting

### General
- Check [README.md - Troubleshooting](README.md#-troubleshooting)

### Setup Issues
- Run `python verify_setup.py` for diagnostics

### Pipeline Issues
- Check logs in `python pipeline/ingest.py` output
- Run `python test_pipeline.py` to identify problems

### API Issues
- Check Flask logs: `flask run` output
- Test endpoints: `python api_examples.py`

### UI Issues
- Check browser console (F12)
- Verify API is running: `curl http://localhost:5000/api/health`

---

## 📞 Getting Help

1. **Quick answers**: Check QUICKSTART.md
2. **Detailed info**: Check README.md
3. **Concepts**: Read docs/transaction_log_analysis.md
4. **Examples**: See api_examples.py
5. **Debugging**: Run verify_setup.py and test_pipeline.py

---

## 🎉 You're Ready!

Everything is set up and documented. Choose your path:

- **Just run it**: [QUICKSTART.md](QUICKSTART.md)
- **Understand it**: [README.md](README.md)
- **Learn it**: [docs/transaction_log_analysis.md](docs/transaction_log_analysis.md)
- **Modify it**: Start with pipeline/models.py

**Happy data engineering! 🚀**

---

*Last updated: 2026-05-29*  
*Project Status: ✅ Complete & Production Ready*
