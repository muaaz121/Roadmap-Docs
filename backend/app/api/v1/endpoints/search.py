from typing import List, Optional
from fastapi import APIRouter
from pydantic import BaseModel

from .listings import DB_LISTINGS, Listing

router = APIRouter()


class SearchFilters(BaseModel):
    purpose: Optional[str] = None
    min_price: Optional[int] = None
    max_price: Optional[int] = None
    bedrooms: Optional[int] = None
    amenities: Optional[list[str]] = None


class SearchResponse(BaseModel):
    results: List[Listing]
    total: int


@router.post("/ranked", response_model=SearchResponse)
def ranked_search(filters: SearchFilters):
    items = list(DB_LISTINGS.values())
    if filters.purpose:
        items = [x for x in items if x.purpose == filters.purpose]
    if filters.min_price is not None:
        items = [x for x in items if x.list_price >= filters.min_price]
    if filters.max_price is not None:
        items = [x for x in items if x.list_price <= filters.max_price]
    if filters.bedrooms is not None:
        items = [x for x in items if x.property.bedrooms == filters.bedrooms]
    if filters.amenities:
        req = set(filters.amenities)
        items = [x for x in items if req.issubset(set(x.property.amenities))]

    # naive ranking: lowest price first
    items.sort(key=lambda x: x.list_price)
    return SearchResponse(results=items, total=len(items))
