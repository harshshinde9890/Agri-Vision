from app.schemas.market_schema import MarketPrice


data = {
    "state": "Goa",
    "district": "North Goa",
    "market": "Valpoi APMC",
    "commodity": "Arecanut(Betelnut/Supari)",
    "variety": "White",
    "grade": "Local",
    "arrival_date": "10/08/2026",
    "min_price": 36500,
    "max_price": 36500,
    "modal_price": 36500,
}


market_price = MarketPrice(**data)


print("Schema validation successful!")
print()
print(market_price)
print()
print("Arrival Date:", market_price.arrival_date)
print("Modal Price:", market_price.modal_price)