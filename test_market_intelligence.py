from app.database.database import SessionLocal
from app.services.market_intelligence import (
    MarketIntelligenceService,
)


def main():

    print("=" * 60)
    print("MARKET INTELLIGENCE TEST")
    print("=" * 60)

    db = SessionLocal()

    try:

        service = MarketIntelligenceService(db)

        # ----------------------------------------------
        # Test 1: Commodity analysis
        # ----------------------------------------------

        print("\n1. COMMODITY ANALYSIS")
        print("-" * 60)

        result = service.analyze_commodity(
            "Maize"
        )

        print(result)

        # ----------------------------------------------
        # Test 2: Best market
        # ----------------------------------------------

        print("\n2. BEST MARKET")
        print("-" * 60)

        result = service.find_best_market(
            "Maize"
        )

        print(result)

        # ----------------------------------------------
        # Test 3: Latest prices
        # ----------------------------------------------

        print("\n3. LATEST PRICES")
        print("-" * 60)

        records = service.get_latest_prices(
            limit=5
        )

        print(
            f"Records found: {len(records)}"
        )

        for record in records:

            print(
                f"{record.commodity} | "
                f"{record.market} | "
                f"Modal Price: "
                f"{record.modal_price}"
            )

        print("\n" + "=" * 60)
        print("MARKET INTELLIGENCE TEST COMPLETED")
        print("=" * 60)

    finally:

        db.close()


if __name__ == "__main__":
    main()