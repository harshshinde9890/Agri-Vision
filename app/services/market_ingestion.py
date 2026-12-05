from sqlalchemy.orm import Session

from app.services.market_api import MarketAPIClient
from app.schemas.market_schema import MarketPrice
from app.model.market import MarketPriceDB


class MarketIngestionService:
    """
    Service responsible for:

    1. Fetching market data from Government API
    2. Validating records using Pydantic
    3. Saving records into PostgreSQL
    4. Preventing duplicate records
    """

    def __init__(self, db: Session):

        self.db = db
        self.client = MarketAPIClient()

    def record_exists(
        self,
        market_price: MarketPrice,
    ) -> bool:
        """
        Check whether the same market record already
        exists in PostgreSQL.
        """

        existing_record = (
            self.db.query(MarketPriceDB)
            .filter(
                MarketPriceDB.state == market_price.state,
                MarketPriceDB.district == market_price.district,
                MarketPriceDB.market == market_price.market,
                MarketPriceDB.commodity == market_price.commodity,
                MarketPriceDB.variety == market_price.variety,
                MarketPriceDB.grade == market_price.grade,
                MarketPriceDB.arrival_date
                == market_price.arrival_date,
            )
            .first()
        )

        return existing_record is not None

    def save_record(
        self,
        market_price: MarketPrice,
    ) -> bool:
        """
        Save one validated market record.

        Returns:
            True  -> inserted
            False -> duplicate
        """

        # Check duplicate
        if self.record_exists(market_price):

            return False

        db_record = MarketPriceDB(
            state=market_price.state,
            district=market_price.district,
            market=market_price.market,
            commodity=market_price.commodity,
            variety=market_price.variety,
            grade=market_price.grade,
            arrival_date=market_price.arrival_date,
            min_price=market_price.min_price,
            max_price=market_price.max_price,
            modal_price=market_price.modal_price,
        )

        self.db.add(db_record)

        return True

    def ingest(
        self,
        batch_size: int = 100,
        max_records: int = 100,
    ):
        """
        Fetch market records using pagination and
        save them into PostgreSQL.

        Example:

            batch_size = 100
            max_records = 500

        API calls:

            offset=0
            offset=100
            offset=200
            offset=300
            offset=400
        """

        offset = 0

        total_received = 0
        inserted_count = 0
        duplicate_count = 0
        validation_error_count = 0

        print("=" * 60)
        print("MARKET DATA INGESTION")
        print("=" * 60)

        print(
            f"Batch size : {batch_size}"
        )

        print(
            f"Maximum records : {max_records}"
        )

        while total_received < max_records:

            remaining = max_records - total_received

            current_limit = min(
                batch_size,
                remaining,
            )

            print("\n" + "-" * 60)

            print(
                f"Fetching records "
                f"offset={offset}, "
                f"limit={current_limit}"
            )

            try:

                data = self.client.get_prices(
                    offset=offset,
                    limit=current_limit,
                )

            except Exception as error:

                print(
                    f"API request failed: {error}"
                )

                break

            records = data.get(
                "records",
                []
            )

            if not records:

                print(
                    "No more records available."
                )

                break

            print(
                f"Records received: {len(records)}"
            )

            for record in records:

                try:

                    # --------------------------------
                    # API JSON → Pydantic
                    # --------------------------------

                    market_price = MarketPrice(
                        state=record.get("state"),
                        district=record.get("district"),
                        market=record.get("market"),
                        commodity=record.get("commodity"),
                        variety=record.get("variety"),
                        grade=record.get("grade"),
                        arrival_date=record.get("arrival_date"),
                        min_price=record.get("min_price"),
                        max_price=record.get("max_price"),
                        modal_price=record.get("modal_price"),
                    )

                    # --------------------------------
                    # Save to database
                    # --------------------------------

                    inserted = self.save_record(
                        market_price
                    )

                    if inserted:

                        inserted_count += 1

                    else:

                        duplicate_count += 1

                except Exception as error:

                    validation_error_count += 1

                    print(
                        "\nRecord processing failed:"
                    )

                    print(error)

            # Commit current batch
            try:

                self.db.commit()

                print(
                    "Batch committed successfully."
                )

            except Exception as error:

                self.db.rollback()

                print(
                    "\nDatabase commit failed:"
                )

                print(error)

                break

            received_count = len(records)

            total_received += received_count

            offset += received_count

            # If API returned fewer records than requested,
            # we probably reached the end.
            if received_count < current_limit:

                print(
                    "\nReached end of available records."
                )

                break

        print("\n" + "=" * 60)
        print("INGESTION SUMMARY")
        print("=" * 60)

        print(
            f"Total records received : "
            f"{total_received}"
        )

        print(
            f"Records inserted        : "
            f"{inserted_count}"
        )

        print(
            f"Duplicates skipped      : "
            f"{duplicate_count}"
        )

        print(
            f"Validation errors       : "
            f"{validation_error_count}"
        )

        print("=" * 60)

        return {
            "total_received": total_received,
            "inserted": inserted_count,
            "duplicates": duplicate_count,
            "validation_errors": validation_error_count,
        }