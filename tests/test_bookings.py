"""Integration tests for the hard part: one room, one slot, one active booking."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from fastapi.testclient import TestClient

from app.main import app


def test_free_slot_can_be_booked(client, booking):
    response = client.post("/bookings", json=booking)
    assert response.status_code == 201
    assert response.json()["status"] == "active"
    assert response.json()["booked_by"] == "aysel"


def test_same_room_day_and_slot_cannot_be_booked_twice(client, booking):
    client.post("/bookings", json=booking)
    response = client.post("/bookings", json=booking, headers={"X-User": "tural"})
    assert response.status_code == 409


def test_only_one_of_ten_simultaneous_requests_wins(client, booking):
    barrier = Barrier(10)

    def book(number):
        own_client = TestClient(app, headers={"X-User": f"user{number}"})
        barrier.wait()  # all ten start together
        return own_client.post("/bookings", json=booking).status_code

    with ThreadPoolExecutor(10) as pool:
        statuses = sorted(pool.map(book, range(10)))

    assert statuses == [201] + [409] * 9
    assert len(client.get("/bookings", params={"day": booking["day"]}).json()) == 1


def test_other_slot_day_or_room_does_not_conflict(client, booking):
    other_room = client.post(
        "/rooms", json={"name": "B-202", "kind": "classroom", "capacity": 40}
    ).json()
    client.post("/bookings", json=booking)
    for change in ({"slot_id": 2}, {"day": "2026-12-03"}, {"room_id": other_room["id"]}):
        assert client.post("/bookings", json=booking | change).status_code == 201


def test_cancelled_slot_can_be_booked_again(client, booking):
    first = client.post("/bookings", json=booking).json()
    assert client.post(f"/bookings/{first['id']}/cancel").status_code == 200
    second = client.post("/bookings", json=booking, headers={"X-User": "tural"})
    assert second.status_code == 201


def test_only_owner_can_cancel(client, booking):
    created = client.post("/bookings", json=booking).json()
    response = client.post(f"/bookings/{created['id']}/cancel", headers={"X-User": "tural"})
    assert response.status_code == 403


def test_booking_cannot_be_cancelled_twice(client, booking):
    created = client.post("/bookings", json=booking).json()
    client.post(f"/bookings/{created['id']}/cancel")
    assert client.post(f"/bookings/{created['id']}/cancel").status_code == 409


def test_started_slot_cannot_be_booked(client, booking):
    # The test clock says 1 December 09:00, slot 1 starts at 08:30.
    response = client.post("/bookings", json=booking | {"day": "2026-12-01"})
    assert response.status_code == 422


def test_started_booking_cannot_be_cancelled(client, session, booking):
    from app.bookings.models import Booking

    past = Booking(**booking | {"day": "2026-12-01"}, booked_by="aysel")
    session.add(past)
    session.commit()
    assert client.post(f"/bookings/{past.id}/cancel").status_code == 422


def test_too_many_people_are_rejected(client, booking):
    assert client.post("/bookings", json=booking | {"attendees": 21}).status_code == 422


def test_empty_or_unknown_input(client, booking):
    assert client.post("/bookings", json={}).status_code == 422
    assert client.post("/bookings", json=booking, headers={"X-User": ""}).status_code == 422
    assert client.post("/bookings", json=booking | {"room_id": 999}).status_code == 404
    assert client.post("/bookings", json=booking | {"slot_id": 999}).status_code == 404
    assert client.post("/bookings/999/cancel").status_code == 404


def test_availability_marks_taken_slot(client, booking):
    client.post("/bookings", json=booking)
    slots = client.get(
        f"/rooms/{booking['room_id']}/availability", params={"day": booking["day"]}
    ).json()
    assert [slot["free"] for slot in slots] == [False, True, True, True, True]
