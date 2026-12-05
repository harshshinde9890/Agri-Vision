from app.database.database import SessionLocal
from app.services.market_api import MarketAPIClient
from app.schemas.market_schema import MarketPrice
from app.repositories.market_repository import create_market_price


def main():

    print("=" * 60)
    print("MARKET API → POSTGRESQL TEST")
    print("=" * 60)

    # --------------------------------------------------
    # Create API client
    # --------------------------------------------------

    client = MarketAPIClient()

    # --------------------------------------------------
    # Get one record from Government API
    # --------------------------------------------------

    print("\nFetching market data...")

    data = client.get_prices(
        limit=1
    )

    records = data.get(
        "records",
        []
    )

    if not records:

        print("No market records received.")

        return

    print(
        f"Records received: {len(records)}"
    )

    # --------------------------------------------------
    # Convert API JSON → Pydantic schema
    # --------------------------------------------------

    record = records[0]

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

    print("\nPydantic validation successful.")

    # --------------------------------------------------
    # PostgreSQL
    # --------------------------------------------------

    db = SessionLocal()

    try:

        db_record = create_market_price(
            db=db,
            market_price=market_price,
        )

        print("\nDatabase insertion successful.")

        print(
            f"Database ID: {db_record.id}"
        )

        print(
            f"Commodity: {db_record.commodity}"
        )

        print(
            f"Market: {db_record.market}"
        )

        print(
            f"Modal Price: {db_record.modal_price}"
        )

    except Exception as error:

        db.rollback()

        print(
            "\nDatabase insertion failed."
        )

        print(error)

    finally:

        db.close()


if __name__ == "__main__":
    main()