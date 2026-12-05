from datetime import date

from app.database.database import SessionLocal
from app.repositories.market_repository import MarketRepository


def print_record(record):
    print(
        f"ID         : {record.id}"
    )
    print(
        f"State      : {record.state}"
    )
    print(
        f"District   : {record.district}"
    )
    print(
        f"Market     : {record.market}"
    )
    print(
        f"Commodity  : {record.commodity}"
    )
    print(
        f"Variety    : {record.variety}"
    )
    print(
        f"Grade      : {record.grade}"
    )
    print(
        f"Arrival    : {record.arrival_date}"
    )
    print(
        f"Min Price  : {record.min_price}"
    )
    print(
        f"Max Price  : {record.max_price}"
    )
    print(
        f"Modal Price: {record.modal_price}"
    )
    print("----------------------------------------")


def main():

    print("=" * 60)
    print("MARKET REPOSITORY TEST")
    print("=" * 60)

    db = SessionLocal()

    try:

        repository = MarketRepository(db)

        # ---------------------------------------------
        # Test 1: Latest prices
        # ---------------------------------------------

        print("\n1. LATEST MARKET PRICES")
        print("-" * 40)

        records = repository.get_latest_prices(
            limit=5
        )

        print(
            f"Records found: {len(records)}"
        )

        for record in records:
            print_record(record)

        # ---------------------------------------------
        # Test 2: Commodity
        # ---------------------------------------------

        print("\n2. COMMODITY: Maize")
        print("-" * 40)

        records = repository.get_by_commodity(
            "Maize"
        )

        print(
            f"Records found: {len(records)}"
        )

        for record in records:
            print_record(record)

        # ---------------------------------------------
        # Test 3: State
        # ---------------------------------------------

        print("\n3. STATE: Kerala")
        print("-" * 40)

        records = repository.get_by_state(
            "Kerala"
        )

        print(
            f"Records found: {len(records)}"
        )

        for record in records:
            print_record(record)

        # ---------------------------------------------
        # Test 4: District
        # ---------------------------------------------

        print("\n4. DISTRICT: Wayanad")
        print("-" * 40)

        records = repository.get_by_district(
            "Wayanad"
        )

        print(
            f"Records found: {len(records)}"
        )

        for record in records:
            print_record(record)

        # ---------------------------------------------
        # Test 5: State + Commodity
        # ---------------------------------------------

        print("\n5. STATE + COMMODITY")
        print("-" * 40)

        records = repository.get_by_state_and_commodity(
            state="Kerala",
            commodity="Ashgourd",
        )

        print(
            f"Records found: {len(records)}"
        )

        for record in records:
            print_record(record)

        # ---------------------------------------------
        # Test 6: Get by ID
        # ---------------------------------------------

        print("\n6. GET RECORD BY ID")
        print("-" * 40)

        record = repository.get_by_id(21)

        if record:
            print_record(record)
        else:
            print("Record not found.")

        print("=" * 60)
        print("REPOSITORY TEST COMPLETED")
        print("=" * 60)

    finally:

        db.close()


if __name__ == "__main__":
    main()