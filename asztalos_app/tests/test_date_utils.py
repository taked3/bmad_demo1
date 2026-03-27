"""Tesztek a utils/date_utils.py munkanap-számítási függvényekhez."""
import pytest
from datetime import date

from utils.date_utils import (
    DAILY_HOURS,
    get_next_workday,
    calculate_end_date,
    calculate_working_days,
    add_working_days,
)


# ─── get_next_workday tesztek ──────────────────────────────────────────────────

class TestGetNextWorkday:
    def test_monday_returns_monday(self):
        d = date(2026, 3, 23)  # hétfő
        assert get_next_workday(d) == date(2026, 3, 23)

    def test_friday_returns_friday(self):
        d = date(2026, 3, 27)  # péntek
        assert get_next_workday(d) == date(2026, 3, 27)

    def test_saturday_returns_next_monday(self):
        d = date(2026, 3, 28)  # szombat
        assert get_next_workday(d) == date(2026, 3, 30)  # hétfő

    def test_sunday_returns_next_monday(self):
        d = date(2026, 3, 29)  # vasárnap
        assert get_next_workday(d) == date(2026, 3, 30)  # hétfő

    def test_wednesday_returns_wednesday(self):
        d = date(2026, 3, 25)  # szerda
        assert get_next_workday(d) == date(2026, 3, 25)


# ─── calculate_end_date tesztek ────────────────────────────────────────────────

class TestCalculateEndDate:
    def test_zero_hours_returns_start_date(self):
        start = date(2026, 3, 23)  # hétfő
        assert calculate_end_date(start, 0) == start

    def test_negative_hours_returns_start_date(self):
        start = date(2026, 3, 23)  # hétfő
        assert calculate_end_date(start, -5) == start

    def test_one_day_hours(self):
        """6 óra = 1 munkanap → start_date-en elkészül."""
        start = date(2026, 3, 23)  # hétfő
        assert calculate_end_date(start, 6.0) == date(2026, 3, 23)

    def test_two_days_hours(self):
        """12 óra = 2 munkanap → start + 1 munkanap."""
        start = date(2026, 3, 23)  # hétfő
        assert calculate_end_date(start, 12.0) == date(2026, 3, 24)  # kedd

    def test_fractional_hours_rounds_up(self):
        """7 óra > 6 = 2 munkanapot igényel → start + 1 munkanap."""
        start = date(2026, 3, 23)  # hétfő
        assert calculate_end_date(start, 7.0) == date(2026, 3, 24)  # kedd

    def test_across_weekend(self):
        """Péntek start + 12 óra (2 nap) → következő hétfő."""
        start = date(2026, 3, 27)  # péntek
        result = calculate_end_date(start, 12.0)
        assert result == date(2026, 3, 30)  # hétfő (hétvégét átugorja)

    def test_multi_week_span(self):
        """60 óra = 10 munkanap = 2 teljes hét."""
        start = date(2026, 3, 23)  # hétfő
        result = calculate_end_date(start, 60.0)
        assert result == date(2026, 4, 3)  # 10. munkanap (péntek, 2 hét)

    def test_start_on_saturday_adjusts_to_monday(self):
        """Ha start szombat, az első munkanap a hétfő."""
        start = date(2026, 3, 28)  # szombat
        result = calculate_end_date(start, 6.0)
        assert result == date(2026, 3, 30)  # hétfő

    def test_small_fractional_hours(self):
        """0.5 óra → 1 munkanapot igényel → start_date."""
        start = date(2026, 3, 23)  # hétfő
        assert calculate_end_date(start, 0.5) == date(2026, 3, 23)

    def test_exactly_one_week_hours(self):
        """30 óra = 5 munkanap = 1 hét."""
        start = date(2026, 3, 23)  # hétfő
        result = calculate_end_date(start, 30.0)
        assert result == date(2026, 3, 27)  # péntek


# ─── calculate_working_days tesztek ────────────────────────────────────────────

class TestCalculateWorkingDays:
    def test_zero_hours(self):
        assert calculate_working_days(0) == 0

    def test_negative_hours(self):
        assert calculate_working_days(-1) == 0

    def test_one_day(self):
        assert calculate_working_days(6) == 1

    def test_two_days(self):
        assert calculate_working_days(12) == 2

    def test_three_days(self):
        assert calculate_working_days(18) == 3

    def test_fractional_rounds_up(self):
        """7 óra → 2 nap (ceil)."""
        assert calculate_working_days(7) == 2

    def test_fractional_barely_over(self):
        """6.1 óra → 2 nap."""
        assert calculate_working_days(6.1) == 2

    def test_exact_multiple(self):
        """12.0 óra → pontosan 2 nap."""
        assert calculate_working_days(12.0) == 2

    def test_daily_hours_constant(self):
        assert DAILY_HOURS == 6


# ─── add_working_days tesztek ──────────────────────────────────────────────────

class TestAddWorkingDays:
    def test_add_zero_days(self):
        d = date(2026, 3, 23)
        assert add_working_days(d, 0) == d

    def test_add_one_day_on_thursday(self):
        d = date(2026, 3, 26)  # csütörtök
        assert add_working_days(d, 1) == date(2026, 3, 27)  # péntek

    def test_add_one_day_on_friday_skips_weekend(self):
        d = date(2026, 3, 27)  # péntek
        assert add_working_days(d, 1) == date(2026, 3, 30)  # hétfő

    def test_add_five_days_from_monday(self):
        d = date(2026, 3, 23)  # hétfő
        result = add_working_days(d, 5)
        assert result == date(2026, 3, 30)  # következő hétfő

    def test_negative_days_returns_start(self):
        d = date(2026, 3, 23)
        assert add_working_days(d, -1) == d
