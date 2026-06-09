"""Data models used by the Pomodoro app."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Session:
    """Represents one timer session record."""

    mode: str
    duration_seconds: int
    started_at: datetime
    completed: bool
