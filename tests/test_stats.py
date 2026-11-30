"""Tests for stats.daily_stats and stats.weekly_stats.

Hand-written readings for three situations:
  * normal readings (no gaps)
  * partial gaps (some readings are None)
  * a whole day / week with no valid readings (all None)

A gap means the mean must ignore the missing readings, and a fully missing
day or week keeps its key but reports None for mean, min and max.
"""

from datetime import date, datetime

import pytest

from stationdata import daily_stats, weekly_stats


def _reading(year, month, day, hour, temperature_c):
    return {
        "time": datetime(year, month, day, hour),
        "temperature_c": temperature_c,
    }


# --- daily_stats -----------------------------------------------------------


def test_daily_stats_normal_readings():
    readings = [
        _reading(2026, 9, 13, 0, 14.1),
        _reading(2026, 9, 13, 12, 20.0),
        _reading(2026, 9, 13, 23, 17.3),
    ]

    stats = daily_stats(readings)

    assert list(stats) == [date(2026, 9, 13)]
    day = stats[date(2026, 9, 13)]
    assert day["mean"] == pytest.approx(17.1333333333)
    assert day["min"] == 14.1
    assert day["max"] == 20.0


def test_daily_stats_partial_gaps():
    """Issue #1: the mean must not be pulled down by missing readings."""
    readings = [
        _reading(2026, 9, 13, 0, 14.1),
        _reading(2026, 9, 13, 12, 20.0),
        _reading(2026, 9, 13, 23, None),
    ]

    day = daily_stats(readings)[date(2026, 9, 13)]

    assert day["mean"] == pytest.approx(17.05)  # (14.1 + 20.0) / 2
    assert day["min"] == 14.1
    assert day["max"] == 20.0


def test_daily_stats_whole_day_missing():
    readings = [
        _reading(2026, 9, 13, 0, 14.1),
        _reading(2026, 9, 14, 0, None),
        _reading(2026, 9, 14, 12, None),
    ]

    stats = daily_stats(readings)

    assert stats[date(2026, 9, 14)] == {"mean": None, "min": None, "max": None}


# --- weekly_stats ----------------------------------------------------------


def test_weekly_stats_normal_readings():
    readings = [
        _reading(2026, 9, 7, 10, 10.0),
        _reading(2026, 9, 8, 10, 12.0),
        _reading(2026, 9, 13, 10, 14.0),
    ]

    stats = weekly_stats(readings)

    assert list(stats) == ["2026-W37"]
    week = stats["2026-W37"]
    assert week["mean"] == pytest.approx(12.0)
    assert week["min"] == 10.0
    assert week["max"] == 14.0


def test_weekly_stats_partial_gaps():
    readings = [
        _reading(2026, 9, 7, 10, 10.0),
        _reading(2026, 9, 8, 10, None),
        _reading(2026, 9, 13, 10, 14.0),
    ]

    week = weekly_stats(readings)["2026-W37"]

    assert week["mean"] == pytest.approx(12.0)  # (10.0 + 14.0) / 2
    assert week["min"] == 10.0
    assert week["max"] == 14.0


def test_weekly_stats_whole_week_missing():
    readings = [
        _reading(2026, 9, 7, 10, 10.0),
        _reading(2026, 9, 14, 10, None),
        _reading(2026, 9, 15, 10, None),
    ]

    stats = weekly_stats(readings)

    assert stats["2026-W38"] == {"mean": None, "min": None, "max": None}
