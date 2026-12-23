from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import NotFound
from app.schedule.models import Slot


def list_slots(session: Session) -> list[Slot]:
    return list(session.scalars(select(Slot).order_by(Slot.starts_at)))


def get_slot(session: Session, slot_id: int) -> Slot:
    slot = session.get(Slot, slot_id)
    if slot is None:
        raise NotFound(f"Slot {slot_id} not found")
    return slot
