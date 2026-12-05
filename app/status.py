"""Status rules for a repair request (Member B part, built by Aarav). No Flask, no database."""

PENDING = "Pending review"
ACCEPTED = "Accepted"
DECLINED = "Declined"
COMPLETED = "Completed"
STATUSES = (PENDING, ACCEPTED, DECLINED, COMPLETED)

# The only moves the shop agreed to. Declined and Completed are final.
ALLOWED = {
    PENDING: (ACCEPTED, DECLINED),
    ACCEPTED: (COMPLETED,),
    DECLINED: (),
    COMPLETED: (),
}

NEXT_STEP = {
    PENDING: "Staff will review this request and accept or decline it.",
    ACCEPTED: "The shop will take this repair. This does not reserve a time or charge anything.",
    DECLINED: "The shop can't take this repair. This request is closed.",
    COMPLETED: "The repair is done. This request is closed.",
}


def can_change(current, new):
    """True only if the shop's rules allow moving from current to new."""
    return new in ALLOWED.get(current, ())


def can_flag(status):
    """The Needs follow-up flag can only be set or cleared while Pending review."""
    return status == PENDING
