from datetime import datetime, date

from pydantic import BaseModel, Field, field_validator


class MarketPrice(BaseModel):
    """
    Represents one daily mandi market-price record.
    """

    state: str
    district: str
    market: str
    commodity: str
    variety: str
    grade: str

    arrival_date: date

    min_price: float = Field(ge=0)
    max_price: float = Field(ge=0)
    modal_price: float = Field(ge=0)

    @field_validator("arrival_date", mode="before")
    @classmethod
    def parse_arrival_date(cls, value):
        """
        Convert data.gov.in date format:

            10/08/2026

        into Python date:

            2026-08-10
        """

        if isinstance(value, date):
            return value

        if isinstance(value, str):
            return datetime.strptime(
                value,
                "%d/%m/%Y"
            ).date()

        return value