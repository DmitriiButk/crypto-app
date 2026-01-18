from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class PriceBase(BaseModel):
    """Базовая схема для данных о цене."""
    
    ticker: str = Field(..., description="Тикер валюты (например, btc_usd, eth_usd)")
    price: float = Field(..., description="Индексная цена валюты")
    timestamp: int = Field(..., description="UNIX timestamp цены")


class PriceResponse(PriceBase):
    """Схема ответа для данных о цене."""
    
    model_config = ConfigDict(from_attributes=True)
    
    id: int


class PriceCreate(PriceBase):
    """Схема для создания записи о цене."""
    pass


class TickerEnum:
    """Поддерживаемые тикеры."""
    
    BTC_USD = "btc_usd"
    ETH_USD = "eth_usd"
    
    @classmethod
    def values(cls) -> list[str]:
        return [cls.BTC_USD, cls.ETH_USD]
