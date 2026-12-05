from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.model.market import MarketPriceDB


class MarketRepository:
    """
    Repository responsible for reading market-price
    data from PostgreSQL.
    """

    def __init__(self, db: Session):
        self.db = db

    # ==========================================================
    # LATEST RECORDS
    # ==========================================================

    def get_latest_prices(self, limit: int = 100):
        return (
            self.db.query(MarketPriceDB)
            .order_by(
                MarketPriceDB.arrival_date.desc(),
                MarketPriceDB.id.desc(),
            )
            .limit(limit)
            .all()
        )

    # ==========================================================
    # ALL FILTERED RECORDS
    # ==========================================================

    def get_filtered_prices(
        self,
        state: str | None = None,
        district: str | None = None,
        commodity: str | None = None,
        arrival_date: date | None = None,
        limit: int = 500,
    ):
        """
        Query PostgreSQL using all supplied filters.

        Empty filters are ignored.
        """

        query = self.db.query(MarketPriceDB)

        if state:
            query = query.filter(
                func.lower(MarketPriceDB.state)
                == state.strip().lower()
            )

        if district:
            query = query.filter(
                func.lower(MarketPriceDB.district)
                == district.strip().lower()
            )

        if commodity:
            query = query.filter(
                func.lower(MarketPriceDB.commodity)
                == commodity.strip().lower()
            )

        if arrival_date:
            query = query.filter(
                MarketPriceDB.arrival_date == arrival_date
            )

        query = query.order_by(
            MarketPriceDB.arrival_date.desc(),
            MarketPriceDB.id.desc(),
        )

        total = query.count()

        records = query.limit(limit).all()

        return total, records

    # ==========================================================
    # FILTER OPTIONS
    # ==========================================================

    def get_states(self):
        rows = (
            self.db.query(MarketPriceDB.state)
            .filter(MarketPriceDB.state.isnot(None))
            .distinct()
            .order_by(MarketPriceDB.state.asc())
            .all()
        )

        return [
            row[0]
            for row in rows
            if row[0] and row[0].strip()
        ]

    def get_districts(self, state: str | None = None):

        query = (
            self.db.query(MarketPriceDB.district)
            .filter(MarketPriceDB.district.isnot(None))
        )

        if state:
            query = query.filter(
                func.lower(MarketPriceDB.state)
                == state.strip().lower()
            )

        rows = (
            query
            .distinct()
            .order_by(MarketPriceDB.district.asc())
            .all()
        )

        return [
            row[0]
            for row in rows
            if row[0] and row[0].strip()
        ]

    def get_commodities(
        self,
        state: str | None = None,
        district: str | None = None,
    ):

        query = (
            self.db.query(MarketPriceDB.commodity)
            .filter(MarketPriceDB.commodity.isnot(None))
        )

        if state:
            query = query.filter(
                func.lower(MarketPriceDB.state)
                == state.strip().lower()
            )

        if district:
            query = query.filter(
                func.lower(MarketPriceDB.district)
                == district.strip().lower()
            )

        rows = (
            query
            .distinct()
            .order_by(MarketPriceDB.commodity.asc())
            .all()
        )

        return [
            row[0]
            for row in rows
            if row[0] and row[0].strip()
        ]

    # ==========================================================
    # DATABASE SUMMARY
    # ==========================================================

    def get_summary(self):

        total_records = (
            self.db.query(
                func.count(MarketPriceDB.id)
            ).scalar()
            or 0
        )

        total_commodities = (
            self.db.query(
                func.count(
                    func.distinct(MarketPriceDB.commodity)
                )
            ).scalar()
            or 0
        )

        total_markets = (
            self.db.query(
                func.count(
                    func.distinct(MarketPriceDB.market)
                )
            ).scalar()
            or 0
        )

        total_states = (
            self.db.query(
                func.count(
                    func.distinct(MarketPriceDB.state)
                )
            ).scalar()
            or 0
        )

        return {
            "total_records": total_records,
            "commodities": total_commodities,
            "markets": total_markets,
            "states": total_states,
        }

    # ==========================================================
    # OLD METHODS - KEEP THEM
    # ==========================================================

    def get_by_state(
        self,
        state: str,
        limit: int = 100,
    ):
        return (
            self.db.query(MarketPriceDB)
            .filter(
                func.lower(MarketPriceDB.state)
                == state.strip().lower()
            )
            .order_by(
                MarketPriceDB.arrival_date.desc(),
                MarketPriceDB.id.desc(),
            )
            .limit(limit)
            .all()
        )

    def get_by_district(
        self,
        district: str,
        limit: int = 100,
    ):
        return (
            self.db.query(MarketPriceDB)
            .filter(
                func.lower(MarketPriceDB.district)
                == district.strip().lower()
            )
            .order_by(
                MarketPriceDB.arrival_date.desc(),
                MarketPriceDB.id.desc(),
            )
            .limit(limit)
            .all()
        )

    def get_by_commodity(
        self,
        commodity: str,
        limit: int = 100,
    ):
        return (
            self.db.query(MarketPriceDB)
            .filter(
                func.lower(MarketPriceDB.commodity)
                == commodity.strip().lower()
            )
            .order_by(
                MarketPriceDB.arrival_date.desc(),
                MarketPriceDB.id.desc(),
            )
            .limit(limit)
            .all()
        )

    def get_by_market(
        self,
        market: str,
        limit: int = 100,
    ):
        return (
            self.db.query(MarketPriceDB)
            .filter(
                func.lower(MarketPriceDB.market)
                == market.strip().lower()
            )
            .order_by(
                MarketPriceDB.arrival_date.desc(),
                MarketPriceDB.id.desc(),
            )
            .limit(limit)
            .all()
        )

    def get_by_state_and_commodity(
        self,
        state: str,
        commodity: str,
        limit: int = 100,
    ):
        return (
            self.db.query(MarketPriceDB)
            .filter(
                func.lower(MarketPriceDB.state)
                == state.strip().lower(),
                func.lower(MarketPriceDB.commodity)
                == commodity.strip().lower(),
            )
            .order_by(
                MarketPriceDB.arrival_date.desc(),
                MarketPriceDB.id.desc(),
            )
            .limit(limit)
            .all()
        )

    def get_by_date(
        self,
        arrival_date: date,
        limit: int = 100,
    ):
        return (
            self.db.query(MarketPriceDB)
            .filter(
                MarketPriceDB.arrival_date == arrival_date
            )
            .order_by(
                MarketPriceDB.id.desc()
            )
            .limit(limit)
            .all()
        )

    def get_by_id(
        self,
        record_id: int,
    ):
        return (
            self.db.query(MarketPriceDB)
            .filter(
                MarketPriceDB.id == record_id
            )
            .first()
        )