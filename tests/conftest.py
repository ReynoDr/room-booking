import os
from datetime import datetime

import psycopg
import pytest
from sqlalchemy.engine import make_url

# Tests delete data, so they always use their own database, never DATABASE_URL.
TEST_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://app:app@localhost:5432/rooms_test"
)
os.environ["DATABASE_URL"] = TEST_URL

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.clock import CAMPUS_TZ, get_now  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402

NOW = datetime(2026, 12, 1, 9, 0, tzinfo=CAMPUS_TZ)


@pytest.fixture(scope="session")
def database():
    url = make_url(TEST_URL)
    admin = url.set(drivername="postgresql", database="postgres")
    with psycopg.connect(admin.render_as_string(hide_password=False), autocommit=True) as conn:
        exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", [url.database])
        if exists.fetchone() is None:
            conn.execute(
                psycopg.sql.SQL("CREATE DATABASE {}").format(psycopg.sql.Identifier(url.database))
            )
    config = Config("alembic.ini")
    command.upgrade(config, "head")


@pytest.fixture
def session(database):
    with SessionLocal() as session:
        session.execute(text("TRUNCATE bookings, rooms RESTART IDENTITY"))
        session.commit()
        yield session


@pytest.fixture
def client(session):
    app.dependency_overrides[get_now] = lambda: NOW
    yield TestClient(app, headers={"X-User": "aysel"})
    app.dependency_overrides.clear()


@pytest.fixture
def room(client):
    body = {"name": "A-101", "kind": "lab", "capacity": 20}
    return client.post("/rooms", json=body).json()


@pytest.fixture
def booking(room):
    """Request body for a valid booking: tomorrow, first slot."""
    return {"room_id": room["id"], "slot_id": 1, "day": "2026-12-02", "attendees": 15}
