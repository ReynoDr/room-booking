"""Booking rules that need no database."""

from datetime import date, datetime, time

from app.clock import CAMPUS_TZ
from app.errors import Forbidden, RuleViolation


def check_capacity(attendees: int, capacity: int) -> None:
    if attendees > capacity:
        raise RuleViolation(f"Room holds {capacity} people, {attendees} requested")


def check_not_started(day: date, starts_at: time, now: datetime) -> None:
    if datetime.combine(day, starts_at, CAMPUS_TZ) <= now:
        raise RuleViolation("This slot has already started")


def check_owner(booked_by: str, user: str) -> None:
    if booked_by != user:
        raise Forbidden("Only the person who made the booking can cancel it")
