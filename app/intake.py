"""Intake form route (Member A: Aarav)."""

from flask import Blueprint, redirect, render_template, request, url_for

from .db import add_request
from .validation import BIKE_TYPES, validate_request

bp = Blueprint("intake", __name__)


@bp.route("/new", methods=["GET", "POST"])
def new_request():
    if request.method == "GET":
        return render_template("new.html", values={}, errors={}, bike_types=BIKE_TYPES)
    values, errors = validate_request(request.form)
    if errors:
        return (
            render_template(
                "new.html", values=values, errors=errors, bike_types=BIKE_TYPES
            ),
            400,
        )
    # Save the valid request, then show its receipt (queue part built by Aarav).
    request_id = add_request(values)
    return redirect(url_for("queue.detail", request_id=request_id))
