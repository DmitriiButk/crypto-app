import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import aiohttp

from app.clients import DeribitClient


class TestDeribitClient:
    """Тесты для клиента Deribit API."""

    @pytest.mark.asyncio
    async def test_get_index_price_success(self) -> None:
        """Тест успешного получения цены."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "result": {"index_price": 50000.0}
        })
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)

        with patch.object(aiohttp.ClientSession, 'get', return_value=mock_response):
            async with DeribitClient() as client:
                price = await client.get_index_price("btc_usd")
                assert price == 50000.0

    @pytest.mark.asyncio
    async def test_get_index_price_api_error(self) -> None:
        """Тест обработки ошибки API."""
        mock_response = MagicMock()
        mock_response.status = 500
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)

        with patch.object(aiohttp.ClientSession, 'get', return_value=mock_response):
            async with DeribitClient() as client:
                price = await client.get_index_price("btc_usd")
                assert price is None

    @pytest.mark.asyncio
    async def test_get_index_price_invalid_response(self) -> None:
        """Тест обработки невалидного формата ответа."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={"error": "some error"})
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)

        with patch.object(aiohttp.ClientSession, 'get', return_value=mock_response):
            async with DeribitClient() as client:
                price = await client.get_index_price("btc_usd")
                assert price is None

    @pytest.mark.asyncio
    async def test_get_btc_usd_price(self) -> None:
        """Тест метода получения цены BTC/USD."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "result": {"index_price": 45000.0}
        })
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)

        with patch.object(aiohttp.ClientSession, 'get', return_value=mock_response):
            async with DeribitClient() as client:
                price = await client.get_btc_usd_price()
                assert price == 45000.0

    @pytest.mark.asyncio
    async def test_get_eth_usd_price(self) -> None:
        """Тест метода получения цены ETH/USD."""
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "result": {"index_price": 3000.0}
        })
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)

        with patch.object(aiohttp.ClientSession, 'get', return_value=mock_response):
            async with DeribitClient() as client:
                price = await client.get_eth_usd_price()
                assert price == 3000.0

    @pytest.mark.asyncio
    async def test_context_manager(self) -> None:
        """Тест функциональности асинхронного контекстного менеджера."""
        async with DeribitClient() as client:
            assert client._session is None or not client._session.closed
        
        assert client._session is None or client._session.closed
