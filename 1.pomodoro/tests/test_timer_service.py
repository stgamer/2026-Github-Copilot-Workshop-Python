from services import timer_service


def test_tick_decreases_seconds():
    assert timer_service.tick(100) == 99


def test_tick_does_not_go_negative():
    assert timer_service.tick(0) == 0
    assert timer_service.tick(-3) == 0


def test_is_finished_at_zero():
    assert timer_service.is_finished(0) is True


def test_is_finished_at_positive():
    assert timer_service.is_finished(1) is False


def test_next_mode_work_to_break():
    assert timer_service.next_mode("work") == "short_break"


def test_next_mode_break_to_work():
    assert timer_service.next_mode("short_break") == "work"


def test_format_time_minutes_seconds():
    assert timer_service.format_time(65) == "01:05"
    assert timer_service.format_time(0) == "00:00"


def test_get_initial_duration_uses_default_when_unknown_mode():
    assert timer_service.get_initial_duration("unknown") == timer_service.get_initial_duration("work")
