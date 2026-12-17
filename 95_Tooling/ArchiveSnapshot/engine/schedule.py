"""
File: engine/schedule.py

Purpose
-------
Decide whether a daily snapshot is due. The headless daily runner and the window's daily mode
  both ask the same question, so the answer is written once: has today's run time passed, has
  today's run already happened, and is it too soon to retry after a failure?

Communication / relationships
-----------------------------
Used by automation/daily_snapshot_runner.py (should_run_now, the watcher) and
  ui/settings_tab.py (daily mode in the window). Pure functions of their arguments: nothing here
  reads the clock, the disk or the configuration, so both callers and the tests can pass in
  any time they like. It imports only the standard library.

Settings / parameters
---------------------
daily_due(now, run_hour, run_minute, last_run_date, last_failure=None,
  retry_after=RETRY_AFTER). last_run_date is a YYYY-MM-DD text. last_failure is the time of the last
  failed attempt. parse_run_time(hour, minute) turns two settings into validated integers.

Edge cases
----------
A run is due from the configured time onward on every day it has not already happened, which
  makes a missed run (the computer was off at 02:00) happen when the program next checks. After a
  failure the next attempt waits RETRY_AFTER (one hour) so a folder that keeps failing is not
  retried every minute. parse_run_time raises ValueError, naming the setting, for text that is
  not a whole number or for an hour outside 0-23 or a minute outside 0-59; before 3.0.0 an hour
  of 25 was accepted and simply never ran.

Known limitations
-----------------
Time zones and daylight-saving changes are whatever the caller's `now` says; a local-time clock
  that jumps can make a run happen an hour early or late once. Only one run per calendar day is
  modelled.

Examples
--------
    import datetime
    from engine.schedule import daily_due

    now = datetime.datetime(2026, 12, 16, 2, 5).astimezone()
    daily_due(now, 2, 0, last_run_date="2026-12-15")   # True
    daily_due(now, 2, 0, last_run_date="2026-12-16")   # False
"""

from __future__ import annotations

import datetime

RETRY_AFTER = datetime.timedelta(hours=1)


def parse_run_time(hour: str | int, minute: str | int) -> tuple[int, int]:
    """Return (hour, minute) as validated integers or raise ValueError naming the problem."""
    try:
        parsed_hour = int(str(hour).strip())
    except ValueError:
        raise ValueError("Run hour must be a whole number from 0 to 23.") from None
    try:
        parsed_minute = int(str(minute).strip())
    except ValueError:
        raise ValueError("Run minute must be a whole number from 0 to 59.") from None
    if not 0 <= parsed_hour <= 23:
        raise ValueError("Run hour must be a whole number from 0 to 23.")
    if not 0 <= parsed_minute <= 59:
        raise ValueError("Run minute must be a whole number from 0 to 59.")
    return parsed_hour, parsed_minute


def daily_due(
    now: datetime.datetime,
    run_hour: int,
    run_minute: int,
    last_run_date: str | None,
    last_failure: datetime.datetime | None = None,
    retry_after: datetime.timedelta = RETRY_AFTER,
) -> bool:
    """Return True if the daily snapshot should be started at `now`."""
    if last_run_date == now.strftime("%Y-%m-%d"):
        return False
    if (now.hour, now.minute) < (run_hour, run_minute):
        return False
    if last_failure is not None:
        try:
            if now - last_failure < retry_after:
                return False
        except TypeError:
            pass
    return True
