# Conflict Monitoring API (FastAPI)

Backend take-home solution implementing JWT auth, conflict data browsing, background risk-score averaging, and authenticated user feedback.

## Features
- JWT auth (register/login), bcrypt password hashing.
- Conflict dataset import from CSV (`sample_data.csv`).
- Pagination for conflict data listing.
- Country details lookup (supports multiple countries in one request).
- Background job to compute average country risk score (Celery + Redis) with cached results.
- Authenticated user feedback for an admin1.
- Admin-only delete of conflict data rows by `(country, admin1)`.

## Quickstart (Docker)
1. Put the dataset at `./data/sample_data.csv`.
2. Start services:

```bash
docker compose up --build
```

API: http://localhost:8000
Docs: http://localhost:8000/docs

Default admin (created if no users exist):
- `FIRST_ADMIN_EMAIL` (default: admin@test.com)
- `FIRST_ADMIN_PASSWORD` (default: superadmin123)
