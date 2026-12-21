"""JSON/CSV export and import of synthetic cases (standard library only)."""

from __future__ import annotations

import csv
import io as _io
import json
from pathlib import Path

from .generator import FIELD_TYPES, Case

FIELDS = list(FIELD_TYPES)


def cases_to_json(cases: list[Case]) -> str:
    return json.dumps([c.to_dict() for c in cases], indent=2,
                      ensure_ascii=False) + "\n"


def cases_to_csv(cases: list[Case]) -> str:
    buffer = _io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS)
    writer.writeheader()
    for case in cases:
        writer.writerow(case.to_dict())
    return buffer.getvalue()


def _coerce(row: dict) -> Case:
    values = {}
    for field, kind in FIELD_TYPES.items():
        raw = row[field]
        if kind is bool:
            values[field] = raw if isinstance(raw, bool) else str(raw).lower() == "true"
        elif kind is int:
            values[field] = int(raw)
        elif kind is float:
            values[field] = float(raw)
        else:
            values[field] = str(raw)
    return Case(**values)


def cases_from_json(text: str) -> list[Case]:
    return [_coerce(row) for row in json.loads(text)]


def cases_from_csv(text: str) -> list[Case]:
    return [_coerce(row) for row in csv.DictReader(_io.StringIO(text))]


def write_cases(cases: list[Case], path: str | Path, fmt: str | None = None) -> Path:
    path = Path(path)
    fmt = fmt or path.suffix.lstrip(".").lower()
    if fmt == "json":
        path.write_text(cases_to_json(cases), encoding="utf-8")
    elif fmt == "csv":
        path.write_text(cases_to_csv(cases), encoding="utf-8")
    else:
        raise ValueError(f"unsupported format: {fmt!r} (use json or csv)")
    return path


def read_cases(path: str | Path) -> list[Case]:
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    if suffix == ".json":
        return cases_from_json(text)
    if suffix == ".csv":
        return cases_from_csv(text)
    raise ValueError(f"unsupported file extension: {suffix!r} (use .json or .csv)")
