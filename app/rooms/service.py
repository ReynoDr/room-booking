from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import Conflict, NotFound
from app.rooms.models import Room


def create_room(session: Session, name: str, kind: str, capacity: int) -> Room:
    room = Room(name=name, kind=kind, capacity=capacity)
    session.add(room)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise Conflict(f"Room '{name}' already exists") from exc
    return room


def list_rooms(session: Session, min_capacity: int = 1) -> list[Room]:
    query = select(Room).where(Room.capacity >= min_capacity).order_by(Room.name)
    return list(session.scalars(query))


def get_room(session: Session, room_id: int) -> Room:
    room = session.get(Room, room_id)
    if room is None:
        raise NotFound(f"Room {room_id} not found")
    return room
