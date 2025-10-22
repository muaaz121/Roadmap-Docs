from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime

router = APIRouter()


class Location(BaseModel):
    lat: float
    lon: float


class Property(BaseModel):
    id: str
    type: str = Field(description="apartment|house")
    location: Location
    area_sft: int
    bedrooms: int
    bathrooms: int
    floor: Optional[int] = None
    age_years: Optional[int] = None
    amenities: list[str] = []


class Listing(BaseModel):
    id: str
    property: Property
    purpose: str = Field(description="rent|buy")
    list_price: int
    currency: str = "BDT"
    status: str = "active"
    posted_at: datetime


# In-memory store for MVP
DB_LISTINGS: dict[str, Listing] = {}


@router.get("/", response_model=List[Listing])
def list_listings(
    purpose: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    bedrooms: Optional[int] = None,
    amenities: Optional[str] = None,  # comma-separated
):
    items = list(DB_LISTINGS.values())
    if purpose:
        items = [x for x in items if x.purpose == purpose]
    if min_price is not None:
        items = [x for x in items if x.list_price >= min_price]
    if max_price is not None:
        items = [x for x in items if x.list_price <= max_price]
    if bedrooms is not None:
        items = [x for x in items if x.property.bedrooms == bedrooms]
    if amenities:
        req = set(a.strip() for a in amenities.split(",") if a.strip())
        items = [x for x in items if req.issubset(set(x.property.amenities))]
    return items


@router.get("/{listing_id}", response_model=Listing)
def get_listing(listing_id: str):
    item = DB_LISTINGS.get(listing_id)
    if not item:
        raise HTTPException(status_code=404, detail="Listing not found")
    return item


class ListingCreate(BaseModel):
    property: Property
    purpose: str
    list_price: int
    currency: str = "BDT"


@router.post("/", response_model=Listing, status_code=201)
def create_listing(payload: ListingCreate):
    now = datetime.utcnow()
    listing_id = f"lst_{len(DB_LISTINGS) + 1}"
    listing = Listing(
        id=listing_id,
        property=payload.property,
        purpose=payload.purpose,
        list_price=payload.list_price,
        currency=payload.currency,
        posted_at=now,
    )
    DB_LISTINGS[listing_id] = listing
    return listing
