# Service Operations Dashboard

A compact morning overview of the supplied 30-day, eight-service usage dataset. The React page reads usage and metrics from a FastAPI backend and filters the dashboard by service.

## Run locally

Requires Python 3.11+ and Node.js 20.19+ (or 22.12+).

```sh
python -m pip install -r backend/requirements.txt
npm install
npm --prefix frontend install
npm run dev
```

Open http://localhost:5173. The API runs at http://localhost:8000; interactive docs are at `/docs`. Run backend tests with `npm run test:backend`.

## What the dashboard shows

Request volume, error rate, valid infrastructure cost, average daily P95 latency, daily trends, service-level totals, latency alerts, and dataset quality notes. The service selector updates the KPIs, chart, table, and alert.

## Data handling

The input JSON is read as-is. Exact duplicate rows are omitted from analytical calculations. Missing latency values are excluded only from latency averages. Negative cost is excluded only from cost totals. The unresolved `Payments-API` row is kept for the quality report and excluded from known-service analytics. The missing web-gateway day is reported without creating a synthetic zero row. Error rate is total errors divided by total requests. Latency is an average of daily P95 observations, not a period-wide percentile.

The latency alert compares the first and second halves of available observations for each service; it appears when the later average is at least 50% higher and there are at least six observations.

## API

- `GET /api/health`
- `GET /api/services`
- `GET /api/usage?service=search&start_date=2026-10-01&end_date=2026-10-30&region=ap-southeast-1`
- `GET /api/summary` (same filters)
- `GET /api/services/{service_name}/stats`
- `GET /api/data-quality`
- `GET /api/alerts?service=search`

## Checks and next improvement

Backend tests cover exact duplicate handling, service filtering, exclusion of negative cost from cost totals, and latency alert detection. Missing-latency handling is implemented but does not yet have a dedicated test. With more time, I would add API integration coverage and browser-level checks for the service filter and responsive layout.
