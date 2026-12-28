#!/usr/bin/env python3
"""Washington (idktheCTF 2026, 100 pts) - count the bill's recorded journey.

Handout: washington.png, a series-2017A $1 bill with serial L 39718421J.
The serial identifies the bill on TheCashTracker:
    https://thecashtracker.com/bill/L39718421J

The page is live and editable by anyone.  When the challenge opened, visitors
added dozens of fake sightings dated 2026-12-26, so the headline totals on the
page (39 sightings / 84,769 miles / 2,489 days when first captured) are not
the bill's record.  The original record is the four rows that have been in the
database since 2026-06-16, with sighting dates in 2020 and 2021.

This script reads tracker_snapshot.json (saved by work/washington/scr/
fetch_tracker.py, public read-only endpoint) and counts only rows created
before 2026-12-26.  Offline only: no network code, no submission.

Run:  python -u solve.py
"""

import json
import os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
SNAPSHOT = os.path.join(HERE, "tracker_snapshot.json")
EVENT_DAY = "2026-12-26"          # rows created on this date were added after release
EXPECTED_ORIGINAL = 4


def load_snapshot(path=SNAPSHOT):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def original_rows(rows):
    """Rows that were already in the tracker before the challenge opened."""
    return [r for r in rows if r["created_at"][:10] < EVENT_DAY]


def main():
    snap = load_snapshot()
    rows = snap["sightings"]
    original = original_rows(rows)
    added = len(rows) - len(original)

    print(f"serial: {snap['serial']}")
    print(f"snapshot: {snap['fetched_at_utc']}, {len(rows)} rows "
          f"({len(original)} original, {added} added on {EVENT_DAY})")
    assert len(original) == EXPECTED_ORIGINAL, "expected the four original rows"

    print("\noriginal sightings (created 2026-06-16):")
    for i, r in enumerate(original, 1):
        print(f"  {i}. {r['sighted_at'][:10]}  {r['city']}, {r['state']} ({r['zipcode']})"
              f"  +{r['distance_miles']:.3f} mi  +{r['travel_days']:.3f} days")

    sightings = len(original)
    cities = list(OrderedDict.fromkeys(f"{r['city']}, {r['state']}" for r in original))
    states = list(OrderedDict.fromkeys(r["state"] for r in original))

    miles_exact = sum(r["distance_miles"] for r in original)
    days_exact = sum(r["travel_days"] for r in original)
    miles = round(miles_exact)
    days = round(days_exact)

    # The page rounds every leg before adding them up; check it agrees.
    miles_legs = sum(round(r["distance_miles"]) for r in original)
    days_legs = sum(round(r["travel_days"]) for r in original)
    assert (miles, days) == (miles_legs, days_legs)

    print(f"\ncities ({len(cities)}): " + ", ".join(cities))
    print(f"states ({len(states)}): " + ", ".join(states))
    print(f"miles: {miles_exact:.3f} -> {miles}  (legs rounded: "
          + " + ".join(str(round(r['distance_miles'])) for r in original) + f" = {miles_legs})")
    print(f"days:  {days_exact:.3f} -> {days}  (legs rounded: "
          + " + ".join(str(round(r['travel_days'])) for r in original) + f" = {days_legs})")

    # What the polluted page headline would give, for contrast.
    all_miles = round(sum(r["distance_miles"] for r in rows))
    all_days = round(sum(r["travel_days"] for r in rows))
    print(f"\nlive page headline at snapshot time: {len(rows)} sightings, "
          f"{all_miles:,} miles, {all_days:,} days (rejected: includes {added} rows from {EVENT_DAY})")

    flag = f"idk{{{sightings}_{len(cities)}_{len(states)}_{miles}_{days}}}"
    print("\nflag:", flag)


if __name__ == "__main__":
    main()
