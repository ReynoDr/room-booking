"""Rooms, slots, health check, logs and module boundaries."""

import ast
import json
import logging
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy.exc import OperationalError

from app.db import get_session
from app.logs import JsonFormatter
from app.main import app


def test_rooms_can_be_filtered_by_capacity(client, room):
    client.post("/rooms", json={"name": "B-202", "kind": "classroom", "capacity": 40})
    names = [r["name"] for r in client.get("/rooms", params={"min_capacity": 30}).json()]
    assert names == ["B-202"]


def test_room_name_must_be_unique_and_not_blank(client, room):
    same = {"name": "A-101", "kind": "lab", "capacity": 5}
    assert client.post("/rooms", json=same).status_code == 409
    assert client.post("/rooms", json=same | {"name": "  "}).status_code == 422


def test_five_slots_in_order(client):
    slots = client.get("/slots").json()
    assert [s["starts_at"] for s in slots] == [
        "08:30:00",
        "10:05:00",
        "11:40:00",
        "13:30:00",
        "15:05:00",
    ]


def test_health_ok(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_health_reports_database_failure(client):
    class BrokenSession:
        def execute(self, _):
            raise OperationalError("SELECT 1", {}, Exception("down"))

    app.dependency_overrides[get_session] = BrokenSession
    assert client.get("/health").status_code == 503


def test_log_line_is_json():
    record = logging.LogRecord("app", logging.INFO, "", 0, "booking_created", None, None)
    record.data = {"booking_id": 7}
    line = json.loads(JsonFormatter().format(record))
    assert line["event"] == "booking_created"
    assert line["booking_id"] == 7


def test_models_match_migrations(database):
    command.check(Config("alembic.ini"))


def test_modules_use_only_public_interfaces():
    """app.bookings may import app.rooms, but not app.rooms.models or other internals."""
    modules = {"rooms", "schedule", "bookings"}
    for module in modules:
        for file in Path("app", module).glob("*.py"):
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    parts = node.module.split(".")
                    if len(parts) > 2 and parts[1] in modules:
                        assert parts[1] == module, f"{file} imports {node.module}"
