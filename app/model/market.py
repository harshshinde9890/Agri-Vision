from datetime import date

from sqlalchemy import Date, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class MarketPriceDB(Base):
    """
    SQLAlchemy model for storing daily mandi market-price data.
    """

    __tablename__ = "market_prices"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    state: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    district: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    market: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True,
    )

    commodity: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True,
    )

    variety: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    grade: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    arrival_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    min_price: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    max_price: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    modal_price: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )