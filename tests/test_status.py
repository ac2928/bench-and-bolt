"""My status rule tests (Member B part, built by Aarav). I chose the expected results from the shop's rules."""

import pytest

from app.status import ACCEPTED, COMPLETED, DECLINED, PENDING, can_change


@pytest.mark.parametrize(
    "current,new",
    [
        (PENDING, ACCEPTED),
        (PENDING, DECLINED),
        (ACCEPTED, COMPLETED),
    ],
)
def test_allowed_changes(current, new):
    assert can_change(current, new)


@pytest.mark.parametrize(
    "current,new",
    [
        (PENDING, COMPLETED),  # can't skip Accepted
        (PENDING, PENDING),
        (ACCEPTED, DECLINED),
        (ACCEPTED, PENDING),
        (DECLINED, ACCEPTED),  # Declined is final
        (DECLINED, COMPLETED),
        (COMPLETED, PENDING),  # Completed is final
        (COMPLETED, ACCEPTED),
        (PENDING, "Booked"),  # not a real status
    ],
)
def test_rejected_changes(current, new):
    assert not can_change(current, new)
