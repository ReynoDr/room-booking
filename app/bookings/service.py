import logging
from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.bookings import rules
from app.bookings.models import UNIQUE_ACTIVE_BOOKING, Booking
from app.errors import Conflict, NotFound
from app.rooms import get_room
from app.schedule import get_slot, list_slots

log = logging.getLogger("app.bookings")


def create_booking(
    session: Session,
    room_id: int,
    slot_id: int,
    day: date,
    attendees: int,
    user: str,
    now: datetime,
) -> Booking:
    room = get_room(session, room_id)
    slot = get_slot(session, slot_id)
    rules.check_capacity(attendees, room.capacity)
    rules.check_not_started(day, slot.starts_at, now)

    booking = Booking(
        room_id=room_id, slot_id=slot_id, day=day, attendees=attendees, booked_by=user
    )
    session.add(booking)
    try:
        # We do not SELECT first to see if the slot is free: two requests could both
        # see it free. The unique index lets only one INSERT through.
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if exc.orig.diag.constraint_name != UNIQUE_ACTIVE_BOOKING:
            raise
        log.info("booking_conflict", extra={"data": {"room_id": room_id, "slot_id": slot_id}})
        raise Conflict("This room is already booked for this slot") from exc

    log.info("booking_created", extra={"data": {"booking_id": booking.id}})
    return booking


def cancel_booking(session: Session, booking_id: int, user: str, now: datetime) -> Booking:
    # The row lock makes a second simultaneous cancel wait and then see "cancelled".
    booking = session.get(Booking, booking_id, with_for_update=True)
    if booking is None:
        raise NotFound(f"Booking {booking_id} not found")
    rules.check_owner(booking.booked_by, user)
    if booking.status == "cancelled":
        raise Conflict("This booking is already cancelled")
    rules.check_not_started(booking.day, get_slot(session, booking.slot_id).starts_at, now)

    booking.status = "cancelled"
    session.commit()
    log.info("booking_cancelled", extra={"data": {"booking_id": booking.id}})
    return booking


def list_bookings(session: Session, day: date) -> list[Booking]:
    query = (
        select(Booking)
        .where(Booking.day == day, Booking.status == "active")
        .order_by(Booking.room_id, Booking.slot_id)
    )
    return list(session.scalars(query))


def room_availability(session: Session, room_id: int, day: date) -> list[dict]:
    get_room(session, room_id)
    taken = {b.slot_id for b in list_bookings(session, day) if b.room_id == room_id}
    return [
        {
            "slot_id": slot.id,
            "starts_at": slot.starts_at,
            "ends_at": slot.ends_at,
            "free": slot.id not in taken,
        }
        for slot in list_slots(session)
    ]
