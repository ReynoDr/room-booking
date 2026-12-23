from datetime import time

from sqlalchemy import CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Slot(Base):
    __tablename__ = "slots"
    __table_args__ = (CheckConstraint("starts_at < ends_at", name="ck_slots_order"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    starts_at: Mapped[time] = mapped_column(unique=True)
    ends_at: Mapped[time]
