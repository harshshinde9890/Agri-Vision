from app.database.database import SessionLocal
from app.repositories.market_repository import MarketRepository
from app.schemas.market_schema import MarketPrice


db = SessionLocal()

try:
    market_price = MarketPrice(
        state="Goa",
        district="North Goa",
        market="Valpoi APMC",
        commodity="Arecanut(Betelnut/Supari)",
        variety="White",
        grade="Local",
        arrival_date="10/08/2026",
        min_price=36500,
        max_price=36500,
        modal_price=36500,
    )

    repository = MarketRepository(db)

    saved_record = repository.create_market_price(
        market_price
    )

    print("Market price inserted successfully!")

    print(
        f"ID: {saved_record.id}"
    )

    print(
        f"Commodity: {saved_record.commodity}"
    )

    print(
        f"Modal Price: {saved_record.modal_price}"
    )

finally:
    db.close()