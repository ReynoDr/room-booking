from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.db import get_session
from app.rooms import service

router = APIRouter(prefix="/rooms", tags=["rooms"])


class RoomIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=50)
    kind: Literal["classroom", "lab"]
    capacity: int = Field(ge=1, le=1000)


class RoomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    kind: str
    capacity: int


@router.post("", status_code=201, response_model=RoomOut)
def create_room(body: RoomIn, session: Session = Depends(get_session)):
    return service.create_room(session, body.name, body.kind, body.capacity)


@router.get("", response_model=list[RoomOut])
def list_rooms(min_capacity: int = Query(1, ge=1), session: Session = Depends(get_session)):
    return service.list_rooms(session, min_capacity)
