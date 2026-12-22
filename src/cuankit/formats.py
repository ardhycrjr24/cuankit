"""Formatter output: lines, json, csv, sql."""

from __future__ import annotations

import csv
import io
import json


def render(values: list[str], fmt: str = "lines", column: str = "value", table: str = "seed") -> str:
    fmt = fmt.lower()
    if fmt == "lines":
        return "\n".join(values)
    if fmt == "json":
        return json.dumps([{column: v} for v in values], ensure_ascii=False, indent=2)
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow([column])
        for v in values:
            w.writerow([v])
        return buf.getvalue().rstrip("\n")
    if fmt == "sql":
        esc = lambda v: v.replace("'", "''")  # noqa: E731
        rows = ",\n".join(f"  ('{esc(v)}')" for v in values)
        return f"INSERT INTO {table} ({column}) VALUES\n{rows};"
    raise ValueError(f"format tidak dikenal: {fmt} (pilih: lines, json, csv, sql)")
