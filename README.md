# Shop API

API сервиса покупки товаров: регистрация, JWT-авторизация, товары и корзина.

## Стек
- Python 3.12, FastAPI, асинхронный SQLAlchemy 2.0
- PostgreSQL, asyncpg
- JWT (PyJWT), bcrypt
- Docker / Docker Compose
- pytest, pytest-asyncio, pytest-cov

## Структура
```
app/
  main.py          # приложение и обработчик ошибок
  config.py        # настройки из .env
  database.py      # async engine и сессии
  models.py        # User, Product, Cart, CartItem
  schemas.py       # Pydantic-схемы и валидация
  security.py      # хеширование и JWT
  dependencies.py  # текущий пользователь и администратор
  routers/         # auth, products, cart
tests/             # pytest-тесты
```

## Запуск
```bash
cp .env.example .env
docker compose up --build
```

Swagger: http://localhost:8000/docs

## Локальный запуск
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Тесты и покрытие
```bash
pytest --cov=app --cov-report=term-missing
```

## Основные эндпоинты
| Метод | Путь | Доступ |
|---|---|---|
| POST | /auth/register | все |
| POST | /auth/login | все |
| GET | /auth/me | авторизованные |
| GET | /products | авторизованные |
| POST/PUT/DELETE | /products... | администратор |
| GET | /cart | авторизованные |
| POST | /cart/items | авторизованные |
| DELETE | /cart/items/{id} | авторизованные |
| DELETE | /cart | авторизованные |
| GET | /cart/total | авторизованные |

## Администратор
Первого администратора создайте вручную в БД:
```sql
UPDATE users SET is_admin = true WHERE email = 'admin@example.com';
```

## Валидация
- Пароль: от 8 символов, латиница, заглавная буква, спецсимвол `$%&!:`.
- Телефон: `+7` и 10 цифр.
- Email и телефон уникальны.
