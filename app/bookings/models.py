from datetime import date, datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

UNIQUE_ACTIVE_BOOKING = "uq_active_booking"


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("attendees > 0", name="ck_bookings_attendees"),
        CheckConstraint("status IN ('active', 'cancelled')", name="ck_bookings_status"),
        # Only active bookings are unique, so a cancelled slot can be booked again.
        Index(
            UNIQUE_ACTIVE_BOOKING,
            "room_id",
            "day",
            "slot_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    slot_id: Mapped[int] = mapped_column(ForeignKey("slots.id"))
    day: Mapped[date]
    booked_by: Mapped[str] = mapped_column(String(50))
    attendees: Mapped[int]
    status: Mapped[str] = mapped_column(String(10), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
