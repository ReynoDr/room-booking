from datetime import time

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.db import get_session
from app.schedule import service

router = APIRouter(prefix="/slots", tags=["schedule"])


class SlotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    starts_at: time
    ends_at: time


@router.get("", response_model=list[SlotOut])
def list_slots(session: Session = Depends(get_session)):
    return service.list_slots(session)
