from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.api.v1.endpoints.listings import DB_LISTINGS, Listing, Property, Location
from datetime import datetime

app = FastAPI(title="FairRent AI API", version="0.1.0")

# Basic CORS for local dev and dashboards
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/api/health", tags=["health"])
def health_check():
    return {"status": "ok"}

# Versioned API
app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

# Seed a few sample listings for quick testing (on import)
def _seed():
    if DB_LISTINGS:
        return
    now = datetime.utcnow()
    l1 = Listing(
        id="lst_1",
        property=Property(
            id="prop_1",
            type="apartment",
            location=Location(lat=23.8154, lon=90.4253),
            area_sft=1250,
            bedrooms=3,
            bathrooms=3,
            floor=6,
            age_years=5,
            amenities=["elevator", "parking", "generator", "gas"],
        ),
        purpose="rent",
        list_price=95000,
        posted_at=now,
    )
    l2 = Listing(
        id="lst_2",
        property=Property(
            id="prop_2",
            type="apartment",
            location=Location(lat=23.818, lon=90.421),
            area_sft=1600,
            bedrooms=4,
            bathrooms=4,
            floor=10,
            age_years=8,
            amenities=["elevator", "parking", "gas"],
        ),
        purpose="rent",
        list_price=130000,
        posted_at=now,
    )
    l3 = Listing(
        id="lst_3",
        property=Property(
            id="prop_3",
            type="house",
            location=Location(lat=23.812, lon=90.427),
            area_sft=2200,
            bedrooms=4,
            bathrooms=4,
            floor=None,
            age_years=3,
            amenities=["parking", "generator", "gas"],
        ),
        purpose="buy",
        list_price=24500000,
        posted_at=now,
    )
    DB_LISTINGS[l1.id] = l1
    DB_LISTINGS[l2.id] = l2
    DB_LISTINGS[l3.id] = l3

_seed()
