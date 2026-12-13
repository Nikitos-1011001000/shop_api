import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password

TEST_DB = "sqlite+aiosqlite:///./test.db"


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(TEST_DB)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def admin_token(client, db_session):
    admin = User(
        full_name="Admin",
        email="admin@example.com",
        phone="+79990000000",
        hashed_password=hash_password("Admin123!"),
        is_admin=True,
    )
    db_session.add(admin)
    await db_session.commit()
    r = await client.post(
        "/auth/login", json={"login": "admin@example.com", "password": "Admin123!"}
    )
    return r.json()["access_token"]


@pytest_asyncio.fixture
async def user_token(client):
    payload = {
        "full_name": "Test User",
        "email": "user@example.com",
        "phone": "+79991112233",
        "password": "Password1!",
        "password_confirm": "Password1!",
    }
    await client.post("/auth/register", json=payload)
    r = await client.post(
        "/auth/login", json={"login": "user@example.com", "password": "Password1!"}
    )
    return r.json()["access_token"]
