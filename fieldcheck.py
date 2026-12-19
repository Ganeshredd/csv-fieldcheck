"""Validate a CSV locally before importing or sharing it."""
import argparse
import csv
import json
from pathlib import Path
import sys


def validate(stream, required=(), unique=(), delimiter=",", limit=100):
    """Return a privacy-conscious report without including cell contents."""
    reader = csv.reader(stream, delimiter=delimiter, strict=True)
    errors = []
    total = 0
    rows = 0
    def error(code, line, column=None):
        nonlocal total
        total += 1
        if len(errors) < limit:
            item = {"code": code, "line": line}
            if column is not None:
                item["column"] = column
            errors.append(item)

    try:
        header = next(reader, None)
        if not header:
            error("missing_header", 1)
            return {"rows": rows, "error_count": total, "errors": errors}
        normalized = [name.strip() for name in header]
        positions = {}
        for index, name in enumerate(normalized):
            if not name:
                error("blank_header", reader.line_num, index + 1)
            elif name in positions:
                error("duplicate_header", reader.line_num, index + 1)
            else:
                positions[name] = index
        for name in dict.fromkeys([*required, *unique]):
            if name not in positions:
                error("missing_column", reader.line_num, name)
        seen = {name: set() for name in unique if name in positions}
        for row in reader:
            rows += 1
            line = reader.line_num
            if len(row) != len(header):
                error("wrong_field_count", line)
                continue
            for name in dict.fromkeys(required):
                if name in positions and not row[positions[name]].strip():
                    error("empty_required_cell", line, name)
            for name, values in seen.items():
                value = row[positions[name]].strip()
                if not value:
                    error("empty_unique_cell", line, name)
                elif value in values:
                    error("duplicate_value", line, name)
                else:
                    values.add(value)
    except csv.Error:
        error("invalid_csv", reader.line_num or 1)
    return {"rows": rows, "error_count": total, "errors": errors}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--required", action="append", default=[], metavar="COLUMN")
    parser.add_argument("--unique", action="append", default=[], metavar="COLUMN")
    parser.add_argument("--delimiter", default=",", choices=[",", ";", "\t", "|"])
    parser.add_argument("--max-errors", type=int, default=100)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.max_errors < 1:
        parser.error("--max-errors must be positive")
    try:
        with args.file.open(encoding="utf-8-sig", newline="") as stream:
            report = validate(stream, args.required, args.unique, args.delimiter, args.max_errors)
    except (OSError, UnicodeError):
        print("fieldcheck: cannot read a valid UTF-8 file", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=True))
    else:
        print(f"{report['rows']} data rows; {report['error_count']} errors.")
        for error in report["errors"]:
            column = f" column {json.dumps(error['column'])}" if "column" in error else ""
            print(f"line {error['line']}{column}: {error['code']}")
        if report["error_count"] > len(report["errors"]):
            print("Additional errors omitted; increase --max-errors to display them.")
    return int(bool(report["error_count"]))


if __name__ == "__main__":
    sys.exit(main())
