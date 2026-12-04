"""Needs follow-up flag tests (customer's change request, Review 3)."""

import pytest

from app import create_app
from app.status import can_flag

VALID = {"rider_label": "Rider 7", "bike_type": "road", "problem": "Brakes squeak"}


@pytest.fixture()
def db_path(tmp_path):
    return str(tmp_path / "test.sqlite")


@pytest.fixture()
def client(db_path):
    return create_app({"TESTING": True, "DATABASE": db_path}).test_client()


def submit(client):
    """Submit the intake form and return the new request's id."""
    response = client.post("/new", data=VALID)
    return int(response.headers["Location"].rsplit("/", 1)[-1])


def flag(client, request_id, value):
    return client.post(f"/requests/{request_id}/follow-up", data={"flag": value})


def test_only_pending_requests_can_be_flagged():
    assert can_flag("Pending review")
    for status in ("Accepted", "Declined", "Completed"):
        assert not can_flag(status)


def test_new_request_does_not_need_follow_up(client):
    request_id = submit(client)
    assert b"Needs follow-up: No" in client.get(f"/requests/{request_id}").data
    assert b"Needs follow-up</td>" not in client.get("/queue").data


def test_set_and_clear_while_pending(client):
    request_id = submit(client)
    assert flag(client, request_id, "on").status_code == 302
    assert b"Needs follow-up: Yes" in client.get(f"/requests/{request_id}").data
    assert b"Needs follow-up</td>" in client.get("/queue").data
    assert flag(client, request_id, "off").status_code == 302
    assert b"Needs follow-up: No" in client.get(f"/requests/{request_id}").data


def test_flag_survives_a_restart(db_path):
    first_app = create_app({"TESTING": True, "DATABASE": db_path}).test_client()
    request_id = submit(first_app)
    flag(first_app, request_id, "on")
    second_app = create_app({"TESTING": True, "DATABASE": db_path}).test_client()
    assert b"Needs follow-up: Yes" in second_app.get(f"/requests/{request_id}").data


def test_flag_is_read_only_after_pending(client):
    request_id = submit(client)
    flag(client, request_id, "on")
    client.post(f"/requests/{request_id}/status", data={"status": "Accepted"})
    response = flag(client, request_id, "off")
    assert response.status_code == 400
    page = client.get(f"/requests/{request_id}").data
    assert b"Needs follow-up: Yes" in page  # still visible, not changed
    assert b"/follow-up" not in page  # no button once it leaves Pending review


def test_status_rules_unchanged_by_flag(client):
    request_id = submit(client)
    flag(client, request_id, "on")
    response = client.post(
        f"/requests/{request_id}/status", data={"status": "Completed"}
    )
    assert response.status_code == 400
    client.post(f"/requests/{request_id}/status", data={"status": "Declined"})
    assert b"Status: Declined" in client.get(f"/requests/{request_id}").data


def test_bad_flag_value_is_rejected(client):
    request_id = submit(client)
    assert flag(client, request_id, "maybe").status_code == 400
    assert b"Needs follow-up: No" in client.get(f"/requests/{request_id}").data


def test_missing_request_is_404(client):
    assert flag(client, 999, "on").status_code == 404
