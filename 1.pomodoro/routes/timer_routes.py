"""Flask routes for timer actions."""

from flask import Blueprint, jsonify, render_template

from services.timer_service import get_initial_duration

bp = Blueprint("timer", __name__)

_STATE = {
    "mode": "work",
    "remaining_seconds": get_initial_duration("work"),
    "running": False,
}


@bp.get("/")
def index() -> str:
    """Render main timer page."""
    return render_template("index.html")


@bp.post("/api/start")
def start_timer():
    """Start timer and return current state."""
    _STATE["running"] = True
    return jsonify(
        {
            "status": "ok",
            "mode": _STATE["mode"],
            "remaining_seconds": _STATE["remaining_seconds"],
            "running": _STATE["running"],
        }
    )


@bp.post("/api/pause")
def pause_timer():
    """Pause timer and return current state."""
    _STATE["running"] = False
    return jsonify(
        {
            "status": "ok",
            "mode": _STATE["mode"],
            "remaining_seconds": _STATE["remaining_seconds"],
            "running": _STATE["running"],
        }
    )


@bp.post("/api/reset")
def reset_timer():
    """Reset timer to current mode default duration."""
    _STATE["remaining_seconds"] = get_initial_duration(_STATE["mode"])
    _STATE["running"] = False
    return jsonify(
        {
            "status": "ok",
            "mode": _STATE["mode"],
            "remaining_seconds": _STATE["remaining_seconds"],
            "running": _STATE["running"],
        }
    )
