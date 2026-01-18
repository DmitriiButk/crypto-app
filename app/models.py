from sqlalchemy import Column, Integer, String, Float, BigInteger, Index

from app.database import Base


class Price(Base):
    """Модель для хранения цен криптовалют."""
    
    __tablename__ = "prices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(20), nullable=False, index=True)
    price = Column(Float, nullable=False)
    timestamp = Column(BigInteger, nullable=False)

    __table_args__ = (
        Index("ix_prices_ticker_timestamp", "ticker", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<Price(ticker={self.ticker}, price={self.price}, timestamp={self.timestamp})>"
