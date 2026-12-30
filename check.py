"""Flag driving beyond the 11-hour, 14-hour and break limits in a property carrier shift."""

import argparse
import csv
import os
import re
import sys
from pathlib import Path


def check(path):
    elapsed = driven = since_break = pause = 0
    started = False
    for i, row in enumerate(records(path), 2):
        status = row["status"]
        if status not in {"drive", "on", "off", "sleeper"} or not re.fullmatch(
            "[1-9][0-9]{0,6}", row["minutes"]
        ):
            yield f"Row {i}: invalid status or minutes"
            return
        duration = int(row["minutes"])
        if status in {"drive", "on"}:
            started = True
        if not started:
            continue
        elapsed += duration
        if status != "drive":
            pause += duration
            if pause >= 30:
                since_break = 0
            continue
        pause = 0
        driven += duration
        since_break += duration
        for value, limit, label in [
            (driven, 660, "11-hour driving"),
            (elapsed, 840, "14-hour window"),
            (since_break, 480, "30-minute break"),
        ]:
            if value > limit:
                yield f"Row {i}: {label} violation"
    if not started:
        yield "No shift found"


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        fields = reader.fieldnames
        if not fields or len(set(fields)) != len(fields):
            raise ValueError
        found = False
        for row in reader:
            if None in row or None in row.values():
                raise ValueError
            found = True
            yield row
        if not found:
            raise ValueError


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)

    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except (OSError, ValueError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
