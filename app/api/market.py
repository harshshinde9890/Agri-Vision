from datetime import date

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from sqlalchemy.orm import Session

from app.database.database import get_db

from app.repositories.market_repository import (
    MarketRepository
)
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.repositories.market_repository import MarketRepository

router = APIRouter(
    prefix="/api/market",
    tags=["Market Prices"],
)



# --------------------------------------------------
# Helper function
# --------------------------------------------------

def serialize_market_record(record):

    """
    Convert SQLAlchemy market record into
    JSON-compatible dictionary.
    """

    return {

        "id": record.id,

        "state": record.state,

        "district": record.district,

        "market": record.market,

        "commodity": record.commodity,

        "variety": record.variety,

        "grade": record.grade,

        "arrival_date":
            record.arrival_date.isoformat(),

        "min_price": record.min_price,

        "max_price": record.max_price,

        "modal_price": record.modal_price,

    }



# --------------------------------------------------
# 1. Get latest market prices
# --------------------------------------------------

@router.get("/prices")
def get_market_prices(
    limit: int = Query(
        default=500,
        ge=1,
        le=1000,
    ),
    db: Session = Depends(get_db),
):
    repository = MarketRepository(db)

    records = repository.get_latest_prices(
        limit=limit
    )

    total = repository.get_summary()["total_records"]

    return {
        "total": total,
        "count": len(records),
        "records": [
            serialize_market_record(record)
            for record in records
        ],
    }

# --------------------------------------------------
# 2. Get filter options
# --------------------------------------------------

@router.get("/filter-options")
def get_filter_options(

    db: Session = Depends(get_db),

):

    """
    Return distinct values for
    State, District and Commodity.
    """

    repository = MarketRepository(
        db
    )


    return (
        repository
        .get_filter_options()
    )



# --------------------------------------------------
# 3. Get prices using multiple filters
# --------------------------------------------------

@router.get("/prices/filter")
def get_filtered_market_prices(

    state: str | None = Query(
        default=None
    ),

    district: str | None = Query(
        default=None
    ),

    commodity: str | None = Query(
        default=None
    ),

    arrival_date: date | None = Query(
        default=None
    ),

    limit: int = Query(
        default=500,
        ge=1,
        le=500,
    ),

    db: Session = Depends(get_db),

):

    """
    Get market prices using
    State + District + Commodity + Date.
    """

    repository = MarketRepository(
        db
    )


    records = (
        repository
        .get_filtered_prices(

            state=state,

            district=district,

            commodity=commodity,

            arrival_date=arrival_date,

            limit=limit,

        )
    )


    return {

        "count":
            len(records),

        "filters": {

            "state":
                state,

            "district":
                district,

            "commodity":
                commodity,

            "arrival_date":
                (
                    arrival_date.isoformat()
                    if arrival_date
                    else None
                ),

        },

        "records": [

            serialize_market_record(
                record
            )

            for record in records

        ],

    }



# --------------------------------------------------
# 4. Get prices by state
# --------------------------------------------------

@router.get("/prices/state/{state}")
def get_prices_by_state(

    state: str,

    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),

    db: Session = Depends(get_db),

):

    repository = MarketRepository(
        db
    )


    records = (
        repository
        .get_by_state(

            state=state,

            limit=limit,

        )
    )


    return {

        "state":
            state,

        "count":
            len(records),

        "records": [

            serialize_market_record(
                record
            )

            for record in records

        ],

    }



# --------------------------------------------------
# 5. Get prices by district
# --------------------------------------------------

@router.get("/prices/district/{district}")
def get_prices_by_district(

    district: str,

    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),

    db: Session = Depends(get_db),

):

    repository = MarketRepository(
        db
    )


    records = (
        repository
        .get_by_district(

            district=district,

            limit=limit,

        )
    )


    return {

        "district":
            district,

        "count":
            len(records),

        "records": [

            serialize_market_record(
                record
            )

            for record in records

        ],

    }



# --------------------------------------------------
# 6. Get prices by commodity
# --------------------------------------------------

@router.get("/prices/commodity/{commodity}")
def get_prices_by_commodity(

    commodity: str,

    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),

    db: Session = Depends(get_db),

):

    repository = MarketRepository(
        db
    )


    records = (
        repository
        .get_by_commodity(

            commodity=commodity,

            limit=limit,

        )
    )


    return {

        "commodity":
            commodity,

        "count":
            len(records),

        "records": [

            serialize_market_record(
                record
            )

            for record in records

        ],

    }



# --------------------------------------------------
# 7. Get prices by market
# --------------------------------------------------

@router.get("/prices/market/{market}")
def get_prices_by_market(

    market: str,

    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),

    db: Session = Depends(get_db),

):

    repository = MarketRepository(
        db
    )


    records = (
        repository
        .get_by_market(

            market=market,

            limit=limit,

        )
    )


    return {

        "market":
            market,

        "count":
            len(records),

        "records": [

            serialize_market_record(
                record
            )

            for record in records

        ],

    }



# --------------------------------------------------
# 8. Get prices by date
# --------------------------------------------------

@router.get("/prices/date/{arrival_date}")
def get_prices_by_date(

    arrival_date: date,

    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),

    db: Session = Depends(get_db),

):

    repository = MarketRepository(
        db
    )


    records = (
        repository
        .get_by_date(

            arrival_date=arrival_date,

            limit=limit,

        )
    )


    return {

        "arrival_date":
            arrival_date.isoformat(),

        "count":
            len(records),

        "records": [

            serialize_market_record(
                record
            )

            for record in records

        ],

    }


# ==========================================================
# DATABASE SUMMARY
# ==========================================================

@router.get("/summary")
def get_market_summary(
    db: Session = Depends(get_db),
):
    """
    Get statistics from the COMPLETE database.
    """

    repository = MarketRepository(db)

    summary = repository.get_summary()

    return summary


# ==========================================================
# FILTER OPTIONS
# ==========================================================

@router.get("/filter-options")
def get_filter_options(
    state: str | None = Query(
        default=None
    ),

    district: str | None = Query(
        default=None
    ),

    db: Session = Depends(get_db),
):
    """
    Return dropdown values.

    State
        -> all states

    State selected
        -> districts belonging to state

    State + District selected
        -> commodities belonging to that combination
    """

    repository = MarketRepository(db)

    states = repository.get_states()

    districts = repository.get_districts(
        state=state
    )

    commodities = repository.get_commodities(
        state=state,
        district=district,
    )

    return {
        "states": states,
        "districts": districts,
        "commodities": commodities,
    }


# ==========================================================
# COMBINED MARKET FILTER
# ==========================================================

@router.get("/prices/filter")
def filter_market_prices(
    state: str | None = Query(
        default=None
    ),

    district: str | None = Query(
        default=None
    ),

    commodity: str | None = Query(
        default=None
    ),

    arrival_date: date | None = Query(
        default=None
    ),

    limit: int = Query(
        default=500,
        ge=1,
        le=1000,
    ),

    db: Session = Depends(get_db),
):
    """
    Filter market prices directly from PostgreSQL.

    Supported filters:

    state
    district
    commodity
    arrival_date
    """

    repository = MarketRepository(db)

    total, records = repository.get_filtered_prices(
        state=state,
        district=district,
        commodity=commodity,
        arrival_date=arrival_date,
        limit=limit,
    )

    return {
        "total": total,
        "count": len(records),
        "filters": {
            "state": state,
            "district": district,
            "commodity": commodity,
            "arrival_date": (
                arrival_date.isoformat()
                if arrival_date
                else None
            ),
        },
        "records": [
            serialize_market_record(record)
            for record in records
        ],
    }
# --------------------------------------------------
# 9. Get market record by ID
# --------------------------------------------------

@router.get("/prices/id/{record_id}")
def get_market_price_by_id(

    record_id: int,

    db: Session = Depends(get_db),

):

    repository = MarketRepository(
        db
    )


    record = (
        repository
        .get_by_id(
            record_id=record_id
        )
    )


    if record is None:

        raise HTTPException(

            status_code=404,

            detail=
                "Market price record not found.",

        )


    return (
        serialize_market_record(
            record
        )
    )