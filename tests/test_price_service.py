import pytest
from sqlalchemy.orm import Session

from app.models import Price
from app.services import PriceService
from app.schemas import PriceCreate


class TestPriceService:
    """Тесты для PriceService."""

    def test_create_price(self, db_session: Session) -> None:
        """Тест создания новой записи о цене."""
        service = PriceService(db_session)
        price_data = PriceCreate(ticker="btc_usd", price=50000.0, timestamp=1000000)

        result = service.create_price(price_data)

        assert result.id is not None
        assert result.ticker == "btc_usd"
        assert result.price == 50000.0
        assert result.timestamp == 1000000

    def test_get_all_by_ticker(self, db_session: Session) -> None:
        """Тест получения всех цен для тикера."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.add(Price(ticker="eth_usd", price=3000.0, timestamp=1000000))
        db_session.commit()

        service = PriceService(db_session)
        results = service.get_all_by_ticker("btc_usd")

        assert len(results) == 2
        assert all(p.ticker == "btc_usd" for p in results)
        assert results[0].timestamp > results[1].timestamp

    def test_get_latest_by_ticker(self, db_session: Session) -> None:
        """Тест получения последней цены для тикера."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.commit()

        service = PriceService(db_session)
        result = service.get_latest_by_ticker("btc_usd")

        assert result is not None
        assert result.price == 51000.0
        assert result.timestamp == 1000060

    def test_get_latest_by_ticker_not_found(self, db_session: Session) -> None:
        """Тест получения последней цены при отсутствии данных."""
        service = PriceService(db_session)
        result = service.get_latest_by_ticker("btc_usd")

        assert result is None

    def test_get_by_ticker_and_date_range(self, db_session: Session) -> None:
        """Тест получения цен в диапазоне дат."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.add(Price(ticker="btc_usd", price=52000.0, timestamp=1000120))
        db_session.commit()

        service = PriceService(db_session)
        results = service.get_by_ticker_and_date_range(
            "btc_usd",
            start_timestamp=1000050,
            end_timestamp=1000100
        )

        assert len(results) == 1
        assert results[0].price == 51000.0

    def test_get_by_ticker_and_date_range_start_only(self, db_session: Session) -> None:
        """Тест получения цен только с начальным timestamp."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.commit()

        service = PriceService(db_session)
        results = service.get_by_ticker_and_date_range(
            "btc_usd",
            start_timestamp=1000050
        )

        assert len(results) == 1
        assert results[0].price == 51000.0

    def test_get_by_ticker_and_date_range_end_only(self, db_session: Session) -> None:
        """Тест получения цен только с конечным timestamp."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.commit()

        service = PriceService(db_session)
        results = service.get_by_ticker_and_date_range(
            "btc_usd",
            end_timestamp=1000030
        )

        assert len(results) == 1
        assert results[0].price == 50000.0
