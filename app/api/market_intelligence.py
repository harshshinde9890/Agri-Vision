from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.services.market_intelligence import MarketIntelligenceService


router = APIRouter(
    prefix="/api/market/intelligence",
    tags=["Market Intelligence"],
)


# ============================================================
# 1. GET LATEST MARKET PRICES
# ============================================================

@router.get(
    "/latest",
    summary="Get latest market prices",
)
def get_latest_market_prices(
    limit: int = Query(
        default=20,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    """
    Return the latest market price records.
    """

    service = MarketIntelligenceService(db)

    records = service.get_latest_prices(
        limit=limit
    )

    return {
        "count": len(records),
        "records": records,
    }


# ============================================================
# 2. ANALYZE COMMODITY
# ============================================================

@router.get(
    "/commodity/{commodity}",
    summary="Analyze commodity market prices",
)
def analyze_commodity(
    commodity: str,
    db: Session = Depends(get_db),
):
    """
    Analyze market prices for a commodity.

    Returns:

    - Highest modal price
    - Lowest modal price
    - Average modal price
    - Price difference
    - Best market
    """

    service = MarketIntelligenceService(db)

    result = service.analyze_commodity(
        commodity=commodity
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"No market data found for commodity '{commodity}'.",
        )

    return result


# ============================================================
# 3. FIND BEST MARKET
# ============================================================

@router.get(
    "/best-market/{commodity}",
    summary="Find best market for a commodity",
)
def find_best_market(
    commodity: str,
    db: Session = Depends(get_db),
):
    """
    Find the market with the highest modal price
    for a particular commodity.
    """

    service = MarketIntelligenceService(db)

    result = service.find_best_market(
        commodity=commodity
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"No market data found for commodity '{commodity}'.",
        )

    return result