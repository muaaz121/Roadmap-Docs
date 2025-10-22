# FairRent AI Backend (FastAPI)

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

API root: http://localhost:8000

- Health: `GET /api/health`
- Listings: `GET /api/v1/listings`, `POST /api/v1/listings`
- Search: `POST /api/v1/search/ranked`
- Valuation: `GET /api/v1/valuation/property?listing_id=...`, `POST /api/v1/valuation/property`

## Notes
- Uses in-memory storage for listings for MVP scaffolding.
- Replace with Postgres + SQLAlchemy in later step.
