# Service Operations Dashboard

A morning overview of 30 days of usage across eight services. The React dashboard gets its data from a small FastAPI API and lets an operations lead filter by service.

## Requirements

- Python 3.11 or newer
- Node.js 20.19+ or 22.12+

## Install and run

From the repository root, install the backend and frontend dependencies, then start both applications with one command:

```sh
python -m pip install -r backend/requirements.txt
npm install
npm --prefix frontend install
npm run dev
```

Open http://localhost:5173 for the dashboard. The API runs at http://localhost:8000; its interactive docs are at http://localhost:8000/docs. Stop both processes with Ctrl+C.

Run the backend tests with:

```sh
npm run test:backend
```

The suite has four tests covering duplicate removal, service filtering, cost aggregation, and alert detection. It passed with Python 3.13.1. Missing-latency behavior does not yet have a dedicated test.

## Dashboard

The dashboard shows total requests, total errors through the error-rate KPI, valid infrastructure cost, average daily P95 latency, daily request and latency trends, service-level metrics, a latency alert, and data quality notes. The service selector updates the KPIs, chart, table, and alert.

## Data handling

The original `service-usage.json` remains unchanged. Inspection found:

- Two missing latency observations: `media-resize` on 2026-10-05 and `auth-api` on 2026-10-15. They are excluded only from latency averages and displayed as unavailable.
- One exact duplicate: `payments-api` on 2026-10-12. One copy is omitted from analytical calculations.
- One negative cost: `search` on 2026-10-09 (`-$130.28`). It is excluded from cost totals while the record's other metrics remain usable.
- One unresolved service identity: `Payments-API` on 2026-10-19. It is kept in the data quality report and excluded from known-service aggregates; it is not reassigned.
- One missing service-day: `web-gateway` on 2026-10-19. No synthetic zero-usage record is created.

Error rate is total errors divided by total requests, multiplied by 100. Cost totals include only nonnegative costs. Latency is the average of available daily P95 observations, not an overall period P95 percentile.

The latency alert compares the first and second halves of available observations for each service. It appears when there are at least six observations and the later average is at least 50% higher.

## API endpoints

- `GET /api/health`
- `GET /api/services`
- `GET /api/usage` with optional `service`, `start_date`, `end_date`, and `region` filters
- `GET /api/summary` with the same filters
- `GET /api/services/{service_name}/stats`
- `GET /api/data-quality`
- `GET /api/alerts` with an optional `service` filter

## One improvement with more time

Add browser-level tests for the service filter and responsive layout, along with focused tests for missing-latency and unresolved-identity handling.
