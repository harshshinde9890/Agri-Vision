from app.database.database import SessionLocal
from app.services.market_ingestion import MarketIngestionService


def main():

    print("=" * 60)
    print("AGRIINTEL MARKET DATA INGESTION TEST")
    print("=" * 60)

    db = SessionLocal()

    try:

        service = MarketIngestionService(
            db=db
        )

        result = service.ingest(
            batch_size=10,
            max_records=20,
        )

        print("\nFinal result:")
        print(result)

    except Exception as error:

        db.rollback()

        print(
            "\nIngestion failed:"
        )

        print(error)

    finally:

        db.close()


if __name__ == "__main__":
    main()