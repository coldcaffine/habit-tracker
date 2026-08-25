"""
Streak math, kept as pure functions over a list of dates so it can be
unit tested without a database or a live clock.
"""
from datetime import date, timedelta
from typing import List


def longest_streak(sorted_dates: List[date]) -> int:
    if not sorted_dates:
        return 0

    longest = current = 1
    for prev, curr in zip(sorted_dates, sorted_dates[1:]):
        if curr == prev + timedelta(days=1):
            current += 1
        elif curr == prev:
            continue  # defensive: duplicates shouldn't reach here, but don't double-count
        else:
            current = 1
        longest = max(longest, current)
    return longest


def current_streak(sorted_dates: List[date], today: date) -> int:
    """
    Consecutive run ending at `today` or `today - 1 day` (yesterday still
    counts as "alive" — you haven't missed today yet, just not checked in).
    Any gap before that breaks the streak.
    """
    if not sorted_dates:
        return 0

    date_set = set(sorted_dates)
    if today in date_set:
        cursor = today
    elif (today - timedelta(days=1)) in date_set:
        cursor = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    while cursor in date_set:
        streak += 1
        cursor -= timedelta(days=1)
    return streak
