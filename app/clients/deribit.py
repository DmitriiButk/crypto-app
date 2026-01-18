import aiohttp
from typing import Optional
import logging

from app.config import get_settings

logger = logging.getLogger(__name__)


class DeribitClient:
    """Асинхронный клиент для API криптобиржи Deribit."""

    def __init__(self, base_url: Optional[str] = None) -> None:
        """Инициализация клиента Deribit.
        
        Args:
            base_url: Базовый URL для Deribit API. Если не указан, используется из настроек.
        """
        settings = get_settings()
        self._base_url = base_url or settings.deribit_base_url
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Получить или создать aiohttp сессию."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session

    async def close(self) -> None:
        """Закрыть HTTP сессию."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def __aenter__(self) -> "DeribitClient":
        """Вход в асинхронный контекстный менеджер."""
        return self

    async def __aexit__(
        self,
        exc_type: Optional[type],
        exc_val: Optional[BaseException],
        exc_tb: Optional[object]
    ) -> None:
        """Выход из асинхронного контекстного менеджера."""
        await self.close()

    async def get_index_price(self, currency: str) -> Optional[float]:
        """Получить индексную цену для указанной валюты.
        
        Args:
            currency: Код валюты (например, 'btc_usd', 'eth_usd').
            
        Returns:
            Индексная цена или None при ошибке запроса.
        """
        session = await self._get_session()
        url = f"{self._base_url}/public/get_index_price"
        params = {"index_name": currency}

        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    if "result" in data and "index_price" in data["result"]:
                        return data["result"]["index_price"]
                    logger.error(f"Unexpected response format: {data}")
                else:
                    logger.error(f"API request failed with status {response.status}")
        except aiohttp.ClientError as e:
            logger.error(f"HTTP client error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error fetching price: {e}")

        return None

    async def get_btc_usd_price(self) -> Optional[float]:
        """Получить индексную цену BTC/USD."""
        return await self.get_index_price("btc_usd")

    async def get_eth_usd_price(self) -> Optional[float]:
        """Получить индексную цену ETH/USD."""
        return await self.get_index_price("eth_usd")
