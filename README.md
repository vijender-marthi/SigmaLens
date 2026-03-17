# SigmaLens

SigmaLens is an AI data intelligence platform built with **Python (FastAPI)**, **ReactJS + TypeScript**, and **PostgreSQL**. It supports multiple enterprises (multi-tenant) and automates the full analytics lifecycle:

**Upload Dataset → Profiling → KPI Detection → Anomaly Detection → Forecast → Insight Report**

## Architecture

- **Data ingestion layer:** CSV dataset upload per enterprise tenant.
- **Profiling layer:** schema, null analysis, numeric feature detection.
- **KPI detection layer:** statistical KPI extraction (mean, median, P95).
- **Anomaly detection layer:** z-score outlier detection.
- **Forecasting layer:** linear trend projection of key metric.
- **Reporting layer:** persisted insight report retrievable by dataset.

## Multi-tenant support

Each dataset belongs to a tenant enterprise. Multiple enterprises can create isolated datasets and reports using the same platform.

## Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

## PostgreSQL

Use the included compose file to run local PostgreSQL:

```bash
docker compose up -d
```

## Dataset deletion alert

Frontend requires user confirmation before dataset deletion using a browser alert dialog, then calls `DELETE /api/v1/datasets/{dataset_id}`.
