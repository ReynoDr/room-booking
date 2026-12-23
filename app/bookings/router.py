from datetime import date, datetime, time
from typing import Annotated

from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.bookings import service
from app.clock import get_now
from app.db import get_session

router = APIRouter(tags=["bookings"])

DbSession = Annotated[Session, Depends(get_session)]
Now = Annotated[datetime, Depends(get_now)]
User = Annotated[str, Header(alias="X-User", min_length=1, max_length=50)]


class BookingIn(BaseModel):
    room_id: int
    slot_id: int
    day: date
    attendees: int = Field(ge=1)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    slot_id: int
    day: date
    attendees: int
    booked_by: str
    status: str


class AvailabilityOut(BaseModel):
    slot_id: int
    starts_at: time
    ends_at: time
    free: bool


@router.post("/bookings", status_code=201, response_model=BookingOut)
def create_booking(body: BookingIn, session: DbSession, now: Now, user: User):
    return service.create_booking(session, **body.model_dump(), user=user, now=now)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, session: DbSession, now: Now, user: User):
    return service.cancel_booking(session, booking_id, user, now)


@router.get("/bookings", response_model=list[BookingOut])
def list_bookings(day: date, session: DbSession):
    return service.list_bookings(session, day)


@router.get("/rooms/{room_id}/availability", response_model=list[AvailabilityOut])
def room_availability(room_id: int, day: date, session: DbSession):
    return service.room_availability(session, room_id, day)
