"""Queue, saving and status tests through Flask (Member B part, built by Aarav)."""

import pytest

from app import create_app

VALID = {"rider_label": "Rider 12", "bike_type": "city", "problem": "Flat rear tire"}


@pytest.fixture()
def db_path(tmp_path):
    return str(tmp_path / "test.sqlite")


@pytest.fixture()
def client(db_path):
    return create_app({"TESTING": True, "DATABASE": db_path}).test_client()


def submit(client, form=None):
    """Submit the intake form and return the new request's id."""
    response = client.post("/new", data=form or VALID)
    assert response.status_code == 302
    return int(response.headers["Location"].rsplit("/", 1)[-1])


def test_empty_queue_shows_a_message(client):
    assert b"No requests yet" in client.get("/queue").data


def test_valid_request_appears_in_queue_with_exact_values(client):
    submit(client, {**VALID, "preferred_day": "Saturday"})
    page = client.get("/queue").data
    for text in (
        b"Rider 12",
        b"city",
        b"Flat rear tire",
        b"Saturday",
        b"Pending review",
    ):
        assert text in page


def test_queue_is_oldest_first(client):
    submit(client, {**VALID, "rider_label": "Rider 1"})
    submit(client, {**VALID, "rider_label": "Rider 2"})
    page = client.get("/queue").data
    assert page.index(b"Rider 1") < page.index(b"Rider 2")


def test_request_survives_a_restart(db_path):
    first_app = create_app({"TESTING": True, "DATABASE": db_path}).test_client()
    submit(first_app)
    # A brand-new app instance using the same database file still finds it.
    second_app = create_app({"TESTING": True, "DATABASE": db_path}).test_client()
    assert b"Flat rear tire" in second_app.get("/queue").data


def test_happy_path_to_completed(client):
    request_id = submit(client)
    client.post(f"/requests/{request_id}/status", data={"status": "Accepted"})
    client.post(f"/requests/{request_id}/status", data={"status": "Completed"})
    assert b"Status: Completed" in client.get(f"/requests/{request_id}").data
    assert b"Completed" in client.get("/queue").data


def test_completing_a_pending_request_is_rejected(client):
    request_id = submit(client)
    response = client.post(
        f"/requests/{request_id}/status", data={"status": "Completed"}
    )
    assert response.status_code == 400
    assert b"Status: Pending review" in client.get(f"/requests/{request_id}").data


def test_final_status_cannot_change(client):
    request_id = submit(client)
    client.post(f"/requests/{request_id}/status", data={"status": "Declined"})
    response = client.post(
        f"/requests/{request_id}/status", data={"status": "Accepted"}
    )
    assert response.status_code == 400
    assert b"Status: Declined" in client.get(f"/requests/{request_id}").data


def test_detail_never_claims_booking_or_payment(client):
    request_id = submit(client)
    client.post(f"/requests/{request_id}/status", data={"status": "Accepted"})
    page = client.get(f"/requests/{request_id}").data.lower()
    assert b"booked" not in page
    assert b"paid" not in page


def test_missing_request_is_404(client):
    assert client.get("/requests/999").status_code == 404
