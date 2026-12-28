#!/usr/bin/env python3
"""Summarise weekly active usage per team.

New feature: reads usage events and reports active users and total actions
per team for each ISO week. Useful for a team lead's dashboard.

Example:
    python -m democodes.dashboard.team_usage events.json --output usage.json
"""
import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def iso_week(timestamp):
    """Return a label such as '2026-W52' for an ISO timestamp string."""
    year, week, _ = datetime.fromisoformat(timestamp).isocalendar()
    return f"{year}-W{week:02d}"


def summarise(events):
    """Group events by team and week.

    Each event is a dict with: team, user, timestamp (ISO 8601).
    Returns a list of summary rows sorted by week, then team.
    """
    buckets = defaultdict(lambda: {"users": set(), "actions": 0})

    for event in events:
        key = (iso_week(event["timestamp"]), event["team"])
        buckets[key]["users"].add(event["user"])
        buckets[key]["actions"] += 1

    return [
        {
            "week": week,
            "team": team,
            "active_users": len(data["users"]),
            "total_actions": data["actions"],
        }
        for (week, team), data in sorted(buckets.items())
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("events", help="JSON file containing a list of usage events")
    parser.add_argument("--output", default="team_usage.json")
    args = parser.parse_args()

    events = json.loads(Path(args.events).read_text(encoding="utf-8"))
    summary = summarise(events)

    Path(args.output).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {len(summary)} summary row(s) to {args.output}")


if __name__ == "__main__":
    main()
