# AGENTS.md — Service Usage Operations Dashboard

## 1. Project Objective

Build a full-stack service usage operations dashboard for an operations lead.

The application must use the supplied `service-usage.json` dataset containing 30 days of usage information for eight expected services.

The dashboard should help an operations lead understand service health, usage, errors, latency, and infrastructure costs quickly.

This is a time-boxed take-home assignment of approximately 60 minutes.

Prioritize:
1. Correct data processing.
2. A working backend API.
3. A useful and polished frontend dashboard.
4. Correct filtering and calculations.
5. Basic automated tests.
6. Clear documentation.

Do not over-engineer the application.

## 2. Technology Stack

### Backend
- Python 3.11+
- FastAPI
- Pydantic
- Uvicorn
- Pytest

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- Recharts
- Lucide React icons

Use standard React hooks for state management. Do not introduce Redux or another complex state management library.

Use native fetch or Axios for API communication.

### Architecture

Keep the project organized into:

- `backend/`: FastAPI application and data processing.
- `frontend/`: React application.
- `tests/`: Backend data-processing tests.
- `data/`: Original JSON dataset, if needed by the chosen structure.

The original JSON must remain unchanged.

## 3. Dataset Information

Dataset filename: `service-usage.json`

The dataset contains these fields:

- `date`: Date of observation.
- `service`: Service name.
- `region`: Deployment region.
- `requests`: Number of requests.
- `errors`: Number of failed requests.
- `p95_ms`: 95th percentile latency in milliseconds.
- `cost_usd`: Cost in US dollars.

Expected services:

1. auth-api
2. payments-api
3. search
4. notifications
5. reports
6. media-resize
7. web-gateway
8. ledger

The dataset covers October 1 through October 30, 2026.

There are 241 raw records.

## 4. Known Data Quality Issues

Inspect and independently verify these observations before implementing the cleaning logic.

### Issue A: Missing latency

Two records contain `p95_ms: null`.

- media-resize on 2026-10-05.
- auth-api on 2026-10-15.

Handling:
- Do not replace null with zero.
- Exclude missing latency from latency calculations.
- Preserve other valid fields in those records.
- Represent missing latency as N/A in the UI.
- Keep track of missing latency records.

### Issue B: Exact duplicate

The payments-api record for 2026-10-12 appears twice with identical values.

Handling:
- Remove one exact copy from analytical calculations.
- Preserve the original dataset.
- Record the duplicate count in data quality statistics.

### Issue C: Negative cost

The search record on 2026-10-09 has:

`cost_usd = -130.28`

Handling:
- Do not change it to a positive value.
- Do not silently replace it with zero.
- Exclude this value from valid cost aggregation.
- Preserve the record and its other valid metrics.
- Report the invalid cost in the data quality section.

### Issue D: Inconsistent service name

There is a record on 2026-10-19 with:

`service = "Payments-API"`

The standard service name elsewhere is `payments-api`.

There is also a normal payments-api record on the same date.

The suspicious record has unusually high request volume and resembles web-gateway traffic.

Handling:
- Do not automatically assign it to web-gateway.
- Do not merge it into payments-api without acknowledging the conflict.
- Preserve the original record.
- Flag it as an unresolved service identity issue.
- Exclude it from known-service-specific aggregates until its identity is resolved.
- Show it in the data quality report as an unassigned record.

### Issue E: Missing service-day

The web-gateway record for 2026-10-19 is missing.

Handling:
- Do not invent a record.
- Do not assume zero usage.
- Show the missing day as unavailable.
- Report the missing service-day combination.

### Important data processing principles

Maintain separate representations of:

1. Original raw data.
2. Validated records.
3. Records accepted for analytical aggregation.
4. Records excluded or flagged for review.

Do not discard entire records when only one field is invalid.

For example, the negative cost should not invalidate the record's valid request count or latency.

Keep a transparent record of every cleaning decision.

## 5. Backend Requirements

Build a FastAPI application.

Suggested endpoints:

### GET /api/health

Returns API health status.

### GET /api/services

Returns the list of eight expected services.

### GET /api/usage

Returns usage records.

Support optional query parameters:

- `service`
- `start_date`
- `end_date`
- `region`

Filtering must be applied consistently.

### GET /api/summary

Returns calculated dashboard metrics for the selected filters.

Suggested response fields:

- total_requests
- total_errors
- error_rate
- total_cost_usd
- service_count
- record_count

Ensure all KPI values are calculated from the same filtered dataset.

The error rate must be calculated using:

`(total_errors / total_requests) * 100`

Do not calculate the overall error rate by averaging daily error percentages.

### GET /api/services/{service_name}/stats

Returns statistics for an individual service.

Include:
- Total requests.
- Total errors.
- Error rate.
- Average daily P95 latency.
- Valid total cost.
- Daily usage information.

### GET /api/data-quality

Returns:
- Raw record count.
- Exact duplicate count.
- Valid analytical record count.
- Missing latency count.
- Invalid cost count.
- Unresolved service identity count.
- Missing service-day count.
- Excluded record count.
- Cleaning decisions.

Use appropriate HTTP status codes and validation.

Avoid putting all business logic inside API route handlers.

Create separate data-processing and aggregation modules.

## 6. Data Processing Requirements

Create reusable functions for:

- Loading JSON.
- Validating records.
- Detecting exact duplicates.
- Detecting missing values.
- Detecting invalid numerical values.
- Identifying unexpected service names.
- Detecting missing service-day combinations.
- Applying filters.
- Calculating aggregated metrics.
- Detecting performance degradation.

The original dataset must never be modified.

Use clear Python types and meaningful function names.

Do not create a complicated ETL pipeline.

## 7. Frontend Requirements

Build a clean, professional operations dashboard.

Design direction:

- Modern SaaS analytics dashboard.
- Light theme.
- Neutral backgrounds.
- Clear typography.
- Subtle borders and shadows.
- Consistent spacing.
- Responsive layout.
- Minimal visual clutter.
- Clear distinction between normal and warning states.

The dashboard should feel like a real internal engineering operations tool, not a generic demo.

### Section A: Header

Include:
- Application name: Service Operations Dashboard.
- Dataset date range.
- Last updated indicator.
- A simple visual identity.

### Section B: KPI Cards

Display four useful metrics:

1. Total Requests.
2. Total Errors.
3. Total Valid Cost (USD).
4. Average Daily P95 Latency.

The metrics must come from the backend API.

Do not hardcode values.

Missing or invalid data must not silently influence calculations.

### Section C: Filters

Provide:

- Service dropdown.
- Start date selector.
- End date selector.
- Reset filters action.

All dashboard components should respond to the selected filters.

Validate that the selected date range is valid.

### Section D: Usage Trends

Use Recharts.

Include:
- Daily request volume.
- Daily error volume.
- Daily P95 latency.

Provide useful tooltips and readable date labels.

Do not represent missing values as zero.

### Section E: Service Performance Table

Display the eight expected services.

Suggested columns:

- Service.
- Region.
- Total Requests.
- Total Errors.
- Error Rate.
- Average Daily P95 Latency.
- Total Cost.
- Health Status.

Allow sorting by important numerical columns.

Highlight services requiring investigation.

### Section F: Performance Alerts

Automatically identify suspicious service trends.

A particularly important observation in this dataset:

Search service P95 latency:

- October 1–20 average: 244.4 ms.
- October 21–30 average: 876.3 ms.
- October 30 latency: 1389 ms.
- October 30 errors: 9911.

The average latency increased by approximately 259%.

Generate an alert explaining the deterioration.

Do not hardcode the alert as a static message.

Implement the comparison using the selected date range or an explicitly defined comparison window.

When there is insufficient data, do not generate misleading alerts.

### Section G: Data Quality Summary

Provide a compact section showing:

- Total raw records.
- Exact duplicates.
- Missing latency values.
- Invalid cost values.
- Unresolved service identities.
- Missing service-day combinations.

Allow the user to understand why some records were excluded from certain calculations.

Use clear labels and explanations.

## 8. Calculation Rules

Be careful with statistical calculations.

### Request totals

Sum valid request counts.

### Error totals

Sum valid error counts.

### Error rate

Calculate:

(total errors / total requests) * 100.

### Cost

Sum only valid non-negative cost values.

### Latency

Calculate the average of available daily P95 observations.

Label it clearly as average daily P95 latency.

Do not claim that averaging daily P95 values produces a true overall 30-day P95 percentile.

### Missing dates

A missing observation is not the same as zero usage.

Represent missing observations as unavailable.

### Filtering

Apply service, date, and region filters consistently to all relevant metrics, charts, and tables.

Keep data quality counts transparent. Distinguish dataset-wide quality issues from issues within the selected filter.

## 9. Testing Requirements

Use Pytest.

At minimum, test:

1. Exact duplicate detection.
2. Null latency handling.
3. Negative cost exclusion.
4. Error-rate calculation.
5. Service filtering.
6. Date-range filtering.
7. Unresolved service identity handling.
8. Missing service-day detection.

Use small test fixtures for individual edge cases.

Do not rely exclusively on manually checking the UI.

Run the tests and fix failures.

## 10. Project Structure

Use a simple structure similar to:

service-usage-dashboard/
│
├── AGENTS.md
├── service-usage.json
├── README.md
├── package.json
├── Makefile
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routes/
│   │   │   ├── usage.py
│   │   │   └── summary.py
│   │   ├── services/
│   │   │   ├── data_loader.py
│   │   │   ├── data_cleaner.py
│   │   │   ├── aggregator.py
│   │   │   └── alerts.py
│   │   └── schemas/
│   │       └── usage.py
│   ├── requirements.txt
│   └── tests/
│
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── pages/
    │   ├── services/
    │   ├── hooks/
    │   ├── types/
    │   ├── App.tsx
    │   └── main.tsx
    ├── package.json
    └── index.html

You may adjust this structure if a simpler organization is more appropriate.

Do not create unnecessary files or abstractions.

## 11. Running the Application

The application must be easy to start.

Provide a simple setup process and one development command to launch both frontend and backend.

Prefer a root-level development script or Makefile.

Document the exact commands.

The frontend should communicate with the backend through the API, not read the JSON directly.

Configure CORS or a Vite development proxy appropriately.

## 12. README Requirements

Create a professional README explaining:

- Project objective.
- Technology stack.
- Application architecture.
- Features.
- Setup instructions.
- How to run the application.
- API endpoints.
- Data quality issues discovered.
- How each issue was handled.
- Calculation definitions.
- Tests performed.
- Known limitations.
- One improvement that could be made with more time.

Be honest about what has and has not been implemented.

## 13. Engineering Rules

- Do not fabricate dataset values.
- Do not hardcode calculated KPI values.
- Do not silently discard invalid records.
- Do not overwrite the original JSON.
- Do not replace null values with zero.
- Do not guess the identity of suspicious records.
- Avoid unnecessary dependencies.
- Keep functions small and readable.
- Use TypeScript types for API responses.
- Handle API loading, error, and empty states.
- Ensure filters remain synchronized.
- Avoid unnecessary abstraction.
- Never claim tests pass without running them.
- Do not add authentication, databases, Docker, or deployment infrastructure unless genuinely required.

## 14. Definition of Done

The project is complete when:

1. The backend starts successfully.
2. The frontend starts successfully.
3. The frontend fetches real data from the backend.
4. The KPI calculations are correct.
5. The service filter works.
6. The date filter works.
7. Charts update when filters change.
8. The service table displays accurate information.
9. Data quality issues are visible.
10. Search service degradation is detected.
11. Backend tests pass.
12. The README explains the project.
13. Both applications can be started through one development command.

## 15. Final Review

Before finishing, behave like a senior engineer reviewing a take-home assignment.

Run the application.

Run the tests.

Inspect the browser console and backend logs.

Verify the calculations against the original JSON.

Test every filter.

Check missing-value handling.

Check responsive layout.

Fix discovered issues.

Finally, provide a concise implementation report containing:

- What was built.
- Architecture decisions.
- Data quality issues handled.
- Tests executed and their results.
- How to run the application.
- Remaining limitations.
- One thing that should be improved with additional time.

Prioritize a correct, understandable, working application over adding more features.