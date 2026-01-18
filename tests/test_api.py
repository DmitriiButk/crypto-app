import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Price


class TestPricesAPI:
    """Тесты для API эндпоинтов цен."""

    def test_get_all_prices_empty(self, client: TestClient) -> None:
        """Тест получения всех цен при пустой базе данных."""
        response = client.get("/prices/all", params={"ticker": "btc_usd"})
        assert response.status_code == 200
        assert response.json() == []

    def test_get_all_prices_with_data(self, client: TestClient, db_session: Session) -> None:
        """Тест получения всех цен при наличии данных в БД."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.commit()

        response = client.get("/prices/all", params={"ticker": "btc_usd"})
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["price"] == 51000.0
        assert data[1]["price"] == 50000.0

    def test_get_all_prices_invalid_ticker(self, client: TestClient) -> None:
        """Тест получения цен с невалидным тикером."""
        response = client.get("/prices/all", params={"ticker": "invalid"})
        assert response.status_code == 400

    def test_get_all_prices_missing_ticker(self, client: TestClient) -> None:
        """Тест получения цен без параметра ticker."""
        response = client.get("/prices/all")
        assert response.status_code == 422

    def test_get_latest_price(self, client: TestClient, db_session: Session) -> None:
        """Тест получения последней цены."""
        db_session.add(Price(ticker="eth_usd", price=3000.0, timestamp=1000000))
        db_session.add(Price(ticker="eth_usd", price=3100.0, timestamp=1000060))
        db_session.commit()

        response = client.get("/prices/latest", params={"ticker": "eth_usd"})
        assert response.status_code == 200
        data = response.json()
        assert data["price"] == 3100.0
        assert data["ticker"] == "eth_usd"

    def test_get_latest_price_not_found(self, client: TestClient) -> None:
        """Тест получения последней цены при отсутствии данных."""
        response = client.get("/prices/latest", params={"ticker": "btc_usd"})
        assert response.status_code == 404

    def test_get_prices_by_date_filter(self, client: TestClient, db_session: Session) -> None:
        """Тест получения цен с фильтром по дате."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.add(Price(ticker="btc_usd", price=52000.0, timestamp=1000120))
        db_session.commit()

        response = client.get(
            "/prices/filter",
            params={"ticker": "btc_usd", "start_timestamp": 1000050, "end_timestamp": 1000100}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["price"] == 51000.0

    def test_get_prices_by_date_start_only(self, client: TestClient, db_session: Session) -> None:
        """Тест получения цен только с начальным timestamp."""
        db_session.add(Price(ticker="btc_usd", price=50000.0, timestamp=1000000))
        db_session.add(Price(ticker="btc_usd", price=51000.0, timestamp=1000060))
        db_session.commit()

        response = client.get(
            "/prices/filter",
            params={"ticker": "btc_usd", "start_timestamp": 1000050}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["price"] == 51000.0

    def test_health_check(self, client: TestClient) -> None:
        """Тест эндпоинта проверки работоспособности."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}
