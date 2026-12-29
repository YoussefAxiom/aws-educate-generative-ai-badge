#!/usr/bin/env python3
"""Check the recorded badge against the rules a badge record has to satisfy.

    python3 src/verify_badge.py
    python3 src/verify_badge.py --record badge/badge.json

This does not call Credly: the record was read from the badge page by hand, and
this script checks that the record is complete, consistent and shaped like a
real Credly badge URL. The point is that the claim in the README is backed by a
file that fails loudly if somebody edits half of it.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

CREDLY_BADGE = re.compile(r"^https://www\.credly\.com/badges/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
REQUIRED = ("title", "issuer", "issued_to", "issued_on", "earning_criteria", "skills", "credly_url")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(record: dict) -> list[str]:
    problems: list[str] = []

    for field in REQUIRED:
        if not record.get(field):
            problems.append(f"missing field: {field}")

    url = record.get("credly_url", "")
    if url and not CREDLY_BADGE.match(url):
        problems.append(f"credly_url is not a Credly badge URL: {url!r}")

    issued = record.get("issued_on", "")
    try:
        when = date.fromisoformat(issued)
        if when > date.today():
            problems.append(f"issued_on is in the future: {issued}")
    except ValueError:
        problems.append(f"issued_on is not an ISO date: {issued!r}")

    skills = record.get("skills") or []
    if len(skills) < 3:
        problems.append(f"fewer than three skills recorded ({len(skills)})")

    if record.get("issuer") and not record["issuer"].strip().endswith(("Certification", "Foundation", "Institute", "Academy")):
        problems.append(f"issuer does not look like an issuing body: {record['issuer']!r}")

    if len(record.get("earning_criteria", "").split()) < 5:
        problems.append("earning criteria is too short to say what was required")

    return problems


def summary(record: dict) -> str:
    return "\n".join([
        f"title:  {record.get('title', '?')}",
        f"issuer: {record.get('issuer', '?')}",
        f"to:     {record.get('issued_to', '?')} on {record.get('issued_on', '?')}",
        f"url:    {record.get('credly_url', '?')}",
        f"skills: {', '.join(record.get('skills', []))}",
    ])


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Verify the badge record.")
    parser.add_argument("--record", type=Path, default=root / "badge" / "badge.json")
    args = parser.parse_args()

    record = load(args.record)
    problems = check(record)
    print(summary(record))
    print()
    if problems:
        print("RESULT: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("RESULT: PASS - the record is complete, the URL is a Credly badge URL, and the date is real")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
