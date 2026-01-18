from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional

from app.models import Price
from app.schemas import PriceCreate


class PriceService:
    """Сервис для управления данными о ценах в базе данных."""

    def __init__(self, db: Session) -> None:
        """Инициализация сервиса с сессией базы данных.
        
        Args:
            db: Сессия SQLAlchemy.
        """
        self._db = db

    def create_price(self, price_data: PriceCreate) -> Price:
        """Создать новую запись о цене.
        
        Args:
            price_data: Данные о цене для сохранения.
            
        Returns:
            Созданный экземпляр модели Price.
        """
        db_price = Price(
            ticker=price_data.ticker,
            price=price_data.price,
            timestamp=price_data.timestamp
        )
        self._db.add(db_price)
        self._db.commit()
        self._db.refresh(db_price)
        return db_price

    def get_all_by_ticker(self, ticker: str) -> list[Price]:
        """Получить все цены для указанного тикера.
        
        Args:
            ticker: Тикер валюты (например, 'btc_usd').
            
        Returns:
            Список записей Price, отсортированных по timestamp по убыванию.
        """
        return (
            self._db.query(Price)
            .filter(Price.ticker == ticker)
            .order_by(desc(Price.timestamp))
            .all()
        )

    def get_latest_by_ticker(self, ticker: str) -> Optional[Price]:
        """Получить последнюю цену для указанного тикера.
        
        Args:
            ticker: Тикер валюты (например, 'btc_usd').
            
        Returns:
            Последняя запись Price или None, если не найдена.
        """
        return (
            self._db.query(Price)
            .filter(Price.ticker == ticker)
            .order_by(desc(Price.timestamp))
            .first()
        )

    def get_by_ticker_and_date_range(
        self,
        ticker: str,
        start_timestamp: Optional[int] = None,
        end_timestamp: Optional[int] = None
    ) -> list[Price]:
        """Получить цены для тикера в указанном диапазоне дат.
        
        Args:
            ticker: Тикер валюты (например, 'btc_usd').
            start_timestamp: Начало диапазона (UNIX timestamp).
            end_timestamp: Конец диапазона (UNIX timestamp).
            
        Returns:
            Список записей Price в указанном диапазоне дат.
        """
        query = self._db.query(Price).filter(Price.ticker == ticker)

        if start_timestamp is not None:
            query = query.filter(Price.timestamp >= start_timestamp)
        if end_timestamp is not None:
            query = query.filter(Price.timestamp <= end_timestamp)

        return query.order_by(desc(Price.timestamp)).all()
