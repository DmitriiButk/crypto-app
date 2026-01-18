# Crypto Price Tracker

Сервис для отслеживания цен криптовалют с биржи Deribit. Каждую минуту получает index price для BTC/USD и ETH/USD и сохраняет в PostgreSQL.

## Функциональность

- **Автоматический сбор данных**: Celery задача каждую минуту получает цены с Deribit API
- **REST API**: FastAPI эндпоинты для получения сохраненных данных
- **Поддерживаемые валюты**: BTC/USD, ETH/USD

## Технологии

- **Python 3.12**
- **FastAPI** - веб-фреймворк для API
- **PostgreSQL** - база данных
- **SQLAlchemy** - ORM
- **Celery + Redis** - периодические задачи
- **aiohttp** - асинхронный HTTP клиент
- **Docker & Docker Compose** - контейнеризация

## Структура проекта

```
crypto-tz/
├── app/
│   ├── __init__.py
│   ├── config.py          # Настройки приложения
│   ├── database.py        # Подключение к БД
│   ├── models.py          # SQLAlchemy модели
│   ├── schemas.py         # Pydantic схемы
│   ├── main.py            # FastAPI приложение
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py      # API эндпоинты
│   ├── clients/
│   │   ├── __init__.py
│   │   └── deribit.py     # Deribit API клиент
│   └── services/
│       ├── __init__.py
│       └── price_service.py  # Бизнес-логика
├── celery_app/
│   ├── __init__.py
│   ├── celery_config.py   # Конфигурация Celery
│   └── tasks.py           # Celery задачи
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_deribit_client.py
│   └── test_price_service.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Быстрый старт

### С Docker (рекомендуется)

1. Клонировать репозиторий:
```bash
git clone https://github.com/DmitriiButk/crypto-app.git
cd crypto-app
```

2. Создать файл `.env`:
```bash
cp .env.example .env
```

3. Запустить все сервисы:
```bash
docker-compose up -d --build
```

Сервисы будут доступны:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### Локальная разработка

1. Создать виртуальное окружение:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

2. Установить зависимости:
```bash
pip install -r requirements.txt
```

3. Настроить переменные окружения в `.env`:
```
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=crypto_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
REDIS_URL=redis://localhost:6379/0
```

4. Запустить PostgreSQL и Redis (например, через Docker):
```bash
docker run -d --name postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=crypto_db -p 5432:5432 postgres:16-alpine
docker run -d --name redis -p 6379:6379 redis:7-alpine
```

5. Запустить приложение:
```bash
uvicorn app.main:app --reload
```

6. В отдельных терминалах запустить Celery:
```bash
# Worker
celery -A celery_app.celery_config worker --loglevel=info

# Beat (планировщик)
celery -A celery_app.celery_config beat --loglevel=info
```

## API Endpoints

### GET /prices/all
Получить все сохраненные цены для указанной валюты.

**Параметры:**
- `ticker` (обязательный): `btc_usd` или `eth_usd`

**Пример:**
```bash
curl "http://localhost:8000/prices/all?ticker=btc_usd"
```

### GET /prices/latest
Получить последнюю цену указанной валюты.

**Параметры:**
- `ticker` (обязательный): `btc_usd` или `eth_usd`

**Пример:**
```bash
curl "http://localhost:8000/prices/latest?ticker=eth_usd"
```

### GET /prices/filter
Получить цены с фильтром по дате.

**Параметры:**
- `ticker` (обязательный): `btc_usd` или `eth_usd`
- `start_timestamp` (опциональный): начало периода (UNIX timestamp)
- `end_timestamp` (опциональный): конец периода (UNIX timestamp)

**Пример:**
```bash
curl "http://localhost:8000/prices/filter?ticker=btc_usd&start_timestamp=1700000000&end_timestamp=1700100000"
```

### GET /health
Проверка работоспособности сервиса.

```bash
curl "http://localhost:8000/health"
```

## Тестирование

```bash
pytest
```

С покрытием:
```bash
pytest --cov=app --cov-report=html
```

## Design Decisions

### 1. Архитектура

**Выбор**: Слоистая архитектура (Layered Architecture)
- **API Layer** (`app/api/`) - обработка HTTP запросов
- **Service Layer** (`app/services/`) - бизнес-логика
- **Data Layer** (`app/models/`) - работа с БД
- **Client Layer** (`app/clients/`) - внешние API

**Причина**: Разделение ответственности, легкость тестирования, возможность замены компонентов.

### 2. Асинхронный HTTP клиент (aiohttp)

**Выбор**: aiohttp для Deribit клиента

**Причина**: 
- Асинхронность позволяет эффективно получать данные для нескольких валют параллельно
- Не блокирует event loop при сетевых операциях
- Поддержка context manager для автоматического закрытия сессии

### 3. Celery для периодических задач

**Выбор**: Celery + Redis + Beat scheduler

**Причина**:
- Надежный механизм планирования задач
- Масштабируемость (можно добавить больше workers)
- Retry механизм при сбоях
- Мониторинг через Flower (опционально)

### 4. PostgreSQL

**Выбор**: PostgreSQL в качестве БД

**Причина**:
- Надежность и production-ready
- Поддержка индексов для быстрого поиска по ticker и timestamp
- Требование задания

### 5. Pydantic для валидации

**Выбор**: Pydantic schemas + Pydantic Settings

**Причина**:
- Автоматическая валидация входных данных
- Генерация OpenAPI документации
- Type hints для IDE поддержки

### 6. Dependency Injection

**Выбор**: FastAPI Depends для внедрения зависимостей

**Причина**:
- Легкость тестирования (можно подменять зависимости)
- Чистый код без глобальных переменных
- Автоматическое управление lifecycle (например, закрытие DB сессии)

### 7. Индексы в БД

**Выбор**: Составной индекс на (ticker, timestamp)

**Причина**:
- Оптимизация частых запросов по ticker с фильтрацией по времени
- Ускорение сортировки по timestamp

### 8. Docker Compose

**Выбор**: Отдельные контейнеры для app, celery worker, celery beat, db, redis

**Причина**:
- Изоляция сервисов
- Простота масштабирования
- Healthchecks для надежного запуска

## Возможные улучшения

1. **Кэширование** - Redis кэш для GET запросов
2. **Rate Limiting** - ограничение запросов к API
3. **Мониторинг** - Prometheus метрики, Grafana дашборды
4. **Алерты** - уведомления при сбоях получения цен
5. **Миграции** - Alembic для версионирования схемы БД
6. **CI/CD** - GitHub Actions / GitLab CI pipeline

