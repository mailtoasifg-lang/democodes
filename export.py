#!/usr/bin/env python3
"""Export records to CSV or JSON.

Enhancement: added JSON output and an optional ISO 8601 date format.
Previously only CSV with the default date format was supported.

Example:
    python -m democodes.export records.json out.csv
    python -m democodes.export records.json out.json --format json --date-format iso
"""
import argparse
import csv
import json
from datetime import date, datetime
from pathlib import Path

DATE_FORMATS = {
    "default": "%d/%m/%Y",  # original behaviour, unchanged for existing users
    "iso": "%Y-%m-%d",      # new in this enhancement
}


def format_value(value, date_format):
    if isinstance(value, (date, datetime)):
        return value.strftime(DATE_FORMATS[date_format])
    return value


def export_records(records, output_path, fmt="csv", date_format="default"):
    """Write records to output_path. Returns the number of rows written."""
    if not records:
        Path(output_path).write_text("", encoding="utf-8")
        return 0

    if fmt == "csv":
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=records[0].keys())
            writer.writeheader()
            for row in records:
                writer.writerow({k: format_value(v, date_format) for k, v in row.items()})

    elif fmt == "json":
        cleaned = [
            {k: format_value(v, date_format) for k, v in row.items()}
            for row in records
        ]
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(cleaned, f, indent=2)

    else:
        raise ValueError(f"Unsupported format: {fmt}")

    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", help="JSON file containing a list of records")
    parser.add_argument("output", help="Destination file")
    parser.add_argument("--format", choices=["csv", "json"], default="csv")
    parser.add_argument("--date-format", choices=list(DATE_FORMATS), default="default")
    args = parser.parse_args()

    records = json.loads(Path(args.input).read_text(encoding="utf-8"))
    count = export_records(records, args.output, args.format, args.date_format)
    print(f"Exported {count} row(s) to {args.output}")


if __name__ == "__main__":
    main()
