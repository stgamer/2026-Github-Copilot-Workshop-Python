"""Application configuration for the Pomodoro app."""

from pathlib import Path

WORK_MINUTES = 25
SHORT_BREAK_MINUTES = 5
LONG_BREAK_MINUTES = 15

MODES = {
    "work": WORK_MINUTES * 60,
    "short_break": SHORT_BREAK_MINUTES * 60,
    "long_break": LONG_BREAK_MINUTES * 60,
}

DB_PATH = Path(__file__).resolve().parent / "pomodoro.db"
