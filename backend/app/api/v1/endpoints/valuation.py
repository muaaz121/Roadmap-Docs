from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .listings import Listing, DB_LISTINGS

router = APIRouter()


class ValuationRequest(BaseModel):
    listing_id: Optional[str] = None
    # Or raw fields for ad-hoc valuation
    area_sft: Optional[int] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    floor: Optional[int] = None
    age_years: Optional[int] = None
    purpose: Optional[str] = None
    amenities: Optional[list[str]] = None


class ValuationResponse(BaseModel):
    fair_price: int
    pct_over_under: float
    label: str
    lower: int
    upper: int


def heuristic_fair_price(listing: Listing | None, req: ValuationRequest) -> int:
    # Simple baseline heuristic for MVP
    base = 80_000 if (listing and listing.purpose == "rent") or req.purpose == "rent" else 12_000_000
    area = (listing.property.area_sft if listing else (req.area_sft or 1000))
    bedrooms = (listing.property.bedrooms if listing else (req.bedrooms or 2))
    amenities = set(listing.property.amenities if listing else (req.amenities or []))

    price = base + area * (150 if (listing and listing.purpose == "rent") or req.purpose == "rent" else 6000)
    price += bedrooms * (20_000 if (listing and listing.purpose == "rent") or req.purpose == "rent" else 300_000)
    if "elevator" in amenities:
        price += 10_000 if (listing and listing.purpose == "rent") or req.purpose == "rent" else 200_000
    if "parking" in amenities:
        price += 8_000 if (listing and listing.purpose == "rent") or req.purpose == "rent" else 150_000
    if "generator" in amenities:
        price += 5_000 if (listing and listing.purpose == "rent") or req.purpose == "rent" else 100_000
    if "gas" in amenities:
        price += 6_000 if (listing and listing.purpose == "rent") or req.purpose == "rent" else 120_000

    return int(price)


@router.get("/property")
def value_listing(listing_id: str):
    listing = DB_LISTINGS.get(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    fair = heuristic_fair_price(listing, ValuationRequest(listing_id=listing_id))
    gap = (listing.list_price - fair) / max(fair, 1)
    label = "Good deal" if gap < -0.05 else ("Fair" if abs(gap) <= 0.05 else "Overpriced")
    band = max(int(0.08 * fair), 10_000)
    return ValuationResponse(
        fair_price=fair,
        pct_over_under=gap,
        label=label,
        lower=fair - band,
        upper=fair + band,
    )


@router.post("/property")
def value_ad_hoc(req: ValuationRequest):
    fair = heuristic_fair_price(None, req)
    list_price = fair  # ad-hoc unknown, assume price equals fair for delta 0
    gap = (list_price - fair) / max(fair, 1)
    label = "Fair"
    band = max(int(0.08 * fair), 10_000)
    return ValuationResponse(
        fair_price=fair,
        pct_over_under=gap,
        label=label,
        lower=fair - band,
        upper=fair + band,
    )
