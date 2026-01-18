from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.services import PriceService
from app.schemas import PriceResponse, TickerEnum

router = APIRouter(prefix="/prices", tags=["prices"])


def validate_ticker(ticker: str) -> str:
    """Проверить, что тикер поддерживается."""
    if ticker not in TickerEnum.values():
        raise HTTPException(
            status_code=400,
            detail=f"Invalid ticker. Supported tickers: {TickerEnum.values()}"
        )
    return ticker


@router.get("/all", response_model=list[PriceResponse])
def get_all_prices(
    ticker: str = Query(..., description="Тикер валюты (btc_usd или eth_usd)"),
    db: Session = Depends(get_db)
) -> list[PriceResponse]:
    """Получить все сохраненные цены для указанной валюты.
    
    Args:
        ticker: Тикер валюты (обязательный query-параметр).
        db: Сессия базы данных.
        
    Returns:
        Список всех записей цен для указанного тикера.
    """
    validate_ticker(ticker)
    service = PriceService(db)
    return service.get_all_by_ticker(ticker)


@router.get("/latest", response_model=Optional[PriceResponse])
def get_latest_price(
    ticker: str = Query(..., description="Тикер валюты (btc_usd или eth_usd)"),
    db: Session = Depends(get_db)
) -> Optional[PriceResponse]:
    """Получить последнюю цену для указанной валюты.
    
    Args:
        ticker: Тикер валюты (обязательный query-параметр).
        db: Сессия базы данных.
        
    Returns:
        Последняя запись цены для указанного тикера.
    """
    validate_ticker(ticker)
    service = PriceService(db)
    price = service.get_latest_by_ticker(ticker)
    if price is None:
        raise HTTPException(status_code=404, detail=f"No prices found for ticker: {ticker}")
    return price


@router.get("/filter", response_model=list[PriceResponse])
def get_prices_by_date(
    ticker: str = Query(..., description="Тикер валюты (btc_usd или eth_usd)"),
    start_timestamp: Optional[int] = Query(None, description="Начальный UNIX timestamp"),
    end_timestamp: Optional[int] = Query(None, description="Конечный UNIX timestamp"),
    db: Session = Depends(get_db)
) -> list[PriceResponse]:
    """Получить цены для указанной валюты с фильтром по дате.
    
    Args:
        ticker: Тикер валюты (обязательный query-параметр).
        start_timestamp: Начало диапазона дат (опционально).
        end_timestamp: Конец диапазона дат (опционально).
        db: Сессия базы данных.
        
    Returns:
        Список записей цен в указанном диапазоне дат.
    """
    validate_ticker(ticker)
    service = PriceService(db)
    return service.get_by_ticker_and_date_range(ticker, start_timestamp, end_timestamp)
