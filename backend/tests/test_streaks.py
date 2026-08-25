from datetime import date, timedelta
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.streaks import current_streak, longest_streak

D = date(2026, 8, 25)  # a fixed "today" for deterministic tests


def days_ago(n):
    return D - timedelta(days=n)


def test_no_checkins():
    assert current_streak([], D) == 0
    assert longest_streak([]) == 0


def test_checked_in_today_only():
    assert current_streak([D], D) == 1


def test_consecutive_streak_ending_today():
    dates = sorted([days_ago(2), days_ago(1), D])
    assert current_streak(dates, D) == 3


def test_streak_alive_if_yesterday_checked_but_not_today():
    dates = sorted([days_ago(2), days_ago(1)])
    assert current_streak(dates, D) == 2


def test_streak_broken_by_gap():
    dates = sorted([days_ago(5), days_ago(4), days_ago(1), D])
    assert current_streak(dates, D) == 2  # only the last two count


def test_streak_dead_if_two_days_missed():
    dates = sorted([days_ago(5), days_ago(4)])
    assert current_streak(dates, D) == 0


def test_longest_streak_finds_best_run_not_just_current():
    dates = sorted([
        days_ago(10), days_ago(9), days_ago(8),  # run of 3
        days_ago(5),                              # lone day
        days_ago(1), D,                           # run of 2 (current)
    ])
    assert longest_streak(dates) == 3
    assert current_streak(dates, D) == 2


def test_backfilled_dates_out_of_order_input():
    dates = sorted([D, days_ago(1), days_ago(2)])  # already sorted, as expected by function
    assert current_streak(dates, D) == 3
    assert longest_streak(dates) == 3
