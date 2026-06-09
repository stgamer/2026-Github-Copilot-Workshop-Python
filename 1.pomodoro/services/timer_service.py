"""Pure timer logic for Pomodoro calculations."""

from config import MODES


def tick(remaining_seconds: int) -> int:
    """Decrease remaining seconds by one and clamp to zero."""
    if remaining_seconds <= 0:
        return 0
    return remaining_seconds - 1


def is_finished(remaining_seconds: int) -> bool:
    """Return True when timer has reached zero."""
    return remaining_seconds == 0


def next_mode(current_mode: str) -> str:
    """Switch mode between work and short break for MVP."""
    if current_mode == "work":
        return "short_break"
    return "work"


def format_time(seconds: int) -> str:
    """Convert seconds to MM:SS format."""
    clamped_seconds = max(0, seconds)
    minutes = clamped_seconds // 60
    remain = clamped_seconds % 60
    return f"{minutes:02}:{remain:02}"


def get_initial_duration(mode: str) -> int:
    """Get default duration seconds for a mode."""
    return MODES.get(mode, MODES["work"])
