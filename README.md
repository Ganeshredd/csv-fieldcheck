# CSV FieldCheck

**Catch broken CSV exports before they break an import, spreadsheet workflow or data pipeline.**

A small, dependency-free Python command-line validator for analysts, developers, students and anyone working with CSV files. It runs locally and never includes cell values in its built-in reports.

## Quick start

Python 3.10+.

```sh
git clone https://github.com/Ganeshredd/csv-fieldcheck.git
cd csv-fieldcheck
python fieldcheck.py samples/example.csv --required name --unique id
```

Expected output:

```text
4 data rows; 3 errors.
line 3 column "name": empty_required_cell
line 4 column "id": duplicate_value
line 5: wrong_field_count
```

## Features

- Detect missing, blank and duplicate headers, malformed CSV quoting and wrong field counts.
- Require named columns and nonblank values using repeatable `--required COLUMN`.
- Check unique, nonblank identifiers with repeatable `--unique COLUMN`.
- Supports quoted commas, multiline cells, UTF-8 BOMs, semicolon, tab and pipe delimiters.
- JSON reports for automation, with error totals and a configurable display limit.
- No third-party dependencies, network calls or file modifications.

```sh
python fieldcheck.py data.csv --required email --required name --unique id --json
python fieldcheck.py export.csv --delimiter ';' --max-errors 20
```

| Exit code | Meaning |
| --- | --- |
| 0 | No validation errors |
| 1 | Validation errors |
| 2 | Invalid command or unreadable input |

## Behavior and limits

Column names and unique values are compared after trimming surrounding whitespace; comparison is case-sensitive. Reported line numbers are physical lines at the end of each CSV record. Wrong-width rows are reported and excluded from cell-level checks. Input is streamed, but uniqueness checking retains distinct values in memory. Reports omit data-cell values; column names and filenames can still be sensitive. This is a structural quality check, not a full schema, type, security, formula-injection or data-correctness validator. Files must use UTF-8.

## Tests

```sh
python -m unittest discover -s tests -v
```

Feedback and reproducible bug reports are welcome. If this tool helps your workflow, consider starring the repository.

MIT license.
