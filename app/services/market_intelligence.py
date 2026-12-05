from sqlalchemy.orm import Session

from app.repositories.market_repository import MarketRepository


class MarketIntelligenceService:
    """
    Business logic for analyzing agricultural
    market prices.
    """

    def __init__(self, db: Session):
        self.repository = MarketRepository(db)

    # --------------------------------------------------
    # Get latest prices
    # --------------------------------------------------

    def get_latest_prices(self, limit: int = 20):
        """
        Return the latest market price records.
        """

        return self.repository.get_latest_prices(
            limit=limit
        )

    # --------------------------------------------------
    # Analyze commodity prices
    # --------------------------------------------------

    def analyze_commodity(
        self,
        commodity: str,
    ):
        """
        Analyze prices for a particular commodity.
        """

        records = self.repository.get_by_commodity(
            commodity=commodity,
            limit=500,
        )

        if not records:
            return None

        prices = [
            float(record.modal_price)
            for record in records
        ]

        highest_record = max(
            records,
            key=lambda record: record.modal_price
        )

        lowest_record = min(
            records,
            key=lambda record: record.modal_price
        )

        average_price = sum(prices) / len(prices)

        return {
            "commodity": commodity,
            "records_analyzed": len(records),

            "highest_price": {
                "price": float(
                    highest_record.modal_price
                ),
                "market": highest_record.market,
                "district": highest_record.district,
                "state": highest_record.state,
            },

            "lowest_price": {
                "price": float(
                    lowest_record.modal_price
                ),
                "market": lowest_record.market,
                "district": lowest_record.district,
                "state": lowest_record.state,
            },

            "average_modal_price": round(
                average_price,
                2,
            ),

            "price_difference": round(
                float(
                    highest_record.modal_price
                    - lowest_record.modal_price
                ),
                2,
            ),
        }

    # --------------------------------------------------
    # Find best market
    # --------------------------------------------------

    def find_best_market(
        self,
        commodity: str,
    ):
        """
        Find the mandi with the highest modal price
        for a commodity.
        """

        records = self.repository.get_by_commodity(
            commodity=commodity,
            limit=500,
        )

        if not records:
            return None

        best_record = max(
            records,
            key=lambda record: record.modal_price
        )

        return {
            "commodity": commodity,
            "best_market": best_record.market,
            "district": best_record.district,
            "state": best_record.state,
            "modal_price": float(
                best_record.modal_price
            ),
            "arrival_date": (
                best_record.arrival_date.isoformat()
            ),
        }