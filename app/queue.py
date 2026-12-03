"""Coordinator queue, request detail and status changes (Member B part, built by Aarav)."""

from flask import Blueprint, abort, redirect, render_template, request, url_for

from .db import change_status, get_request, list_requests
from .status import ALLOWED, NEXT_STEP

bp = Blueprint("queue", __name__)


@bp.get("/")
def home():
    return redirect(url_for("queue.queue_page"))


@bp.get("/queue")
def queue_page():
    return render_template("queue.html", requests=list_requests())


@bp.get("/requests/<int:request_id>")
def detail(request_id):
    row = get_request(request_id)
    if row is None:
        abort(404)
    return render_template(
        "detail.html",
        req=row,
        next_step=NEXT_STEP[row["status"]],
        choices=ALLOWED[row["status"]],
    )


@bp.post("/requests/<int:request_id>/status")
def update_status(request_id):
    if get_request(request_id) is None:
        abort(404)
    if not change_status(request_id, request.form.get("status", "")):
        abort(400, "That status change is not allowed.")
    return redirect(url_for("queue.detail", request_id=request_id))
