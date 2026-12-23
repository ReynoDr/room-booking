"""Unit tests: no database."""

from datetime import date, datetime, time

import pytest

from app.bookings import rules
from app.clock import CAMPUS_TZ
from app.errors import Forbidden, RuleViolation

DAY = date(2026, 12, 1)
START = time(10, 5)


def at(hour, minute):
    return datetime(2026, 12, 1, hour, minute, tzinfo=CAMPUS_TZ)


def test_full_room_is_allowed():
    rules.check_capacity(attendees=20, capacity=20)


def test_more_people_than_capacity_is_rejected():
    with pytest.raises(RuleViolation):
        rules.check_capacity(attendees=21, capacity=20)


def test_slot_is_open_one_minute_before_start():
    rules.check_not_started(DAY, START, now=at(10, 4))


def test_slot_is_closed_at_start_time():
    with pytest.raises(RuleViolation):
        rules.check_not_started(DAY, START, now=at(10, 5))


def test_owner_check():
    rules.check_owner("aysel", "aysel")
    with pytest.raises(Forbidden):
        rules.check_owner("aysel", "tural")
