from fastapi import APIRouter

from app.api.v1.endpoints import listings, search, valuation

api_router = APIRouter()
api_router.include_router(listings.router, prefix="/listings", tags=["listings"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(valuation.router, prefix="/valuation", tags=["valuation"])
