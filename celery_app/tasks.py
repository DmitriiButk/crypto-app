import asyncio
import time
import logging

from celery_app.celery_config import celery_app
from app.clients import DeribitClient
from app.database import get_session_local
from app.services import PriceService
from app.schemas import PriceCreate, TickerEnum

logger = logging.getLogger(__name__)


async def _fetch_and_save_prices() -> dict[str, list[str]]:
    """Получить цены с Deribit и сохранить в базу данных."""
    results = {"success": [], "failed": []}
    
    async with DeribitClient() as client:
        current_timestamp = int(time.time())
        
        for ticker in TickerEnum.values():
            price = await client.get_index_price(ticker)
            
            if price is not None:
                SessionLocal = get_session_local()
                db = SessionLocal()
                try:
                    service = PriceService(db)
                    price_data = PriceCreate(
                        ticker=ticker,
                        price=price,
                        timestamp=current_timestamp
                    )
                    service.create_price(price_data)
                    results["success"].append(ticker)
                    logger.info(f"Saved price for {ticker}: {price}")
                except Exception as e:
                    logger.error(f"Failed to save price for {ticker}: {e}")
                    results["failed"].append(ticker)
                finally:
                    db.close()
            else:
                results["failed"].append(ticker)
                logger.warning(f"Failed to fetch price for {ticker}")
    
    return results


@celery_app.task(name="celery_app.tasks.fetch_prices_task")
def fetch_prices_task() -> dict[str, list[str]]:
    """Задача Celery для получения и сохранения цен криптовалют.
    
    Задача запускается каждую минуту через Celery Beat.
    Получает индексные цены BTC/USD и ETH/USD с Deribit
    и сохраняет их в базу данных.
    
    Returns:
        Словарь со списками 'success' и 'failed' тикеров.
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(_fetch_and_save_prices())
    finally:
        loop.close()
