"""Profile a CSV: per-column type inference, stats, and data-quality flags.

Pure-stdlib (``csv`` + ``statistics``). Designed to give you a fast, honest read
on a tabular dataset — the kind of first look you want before modeling a Kaggle
CSV: what are the columns, how missing are they, what's constant, what's an id,
where do types conflict.
"""

from __future__ import annotations

import csv
import io
import statistics
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime

_DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%d-%m-%Y",
                 "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S")
_BOOLS = {"true", "false", "yes", "no"}


def _is_int(s: str) -> bool:
    try:
        int(s)
        return True
    except ValueError:
        return False


def _is_float(s: str) -> bool:
    try:
        float(s)
        return not _is_int(s)
    except ValueError:
        return False


def _is_bool(s: str) -> bool:
    return s.lower() in _BOOLS


def _is_date(s: str) -> bool:
    for fmt in _DATE_FORMATS:
        try:
            datetime.strptime(s, fmt)
            return True
        except ValueError:
            continue
    return False


def cell_type(value: str) -> str:
    s = value.strip()
    if _is_int(s):
        return "int"
    if _is_float(s):
        return "float"
    if _is_bool(s):
        return "bool"
    if _is_date(s):
        return "date"
    return "str"


_NUMERIC = {"int", "float"}


@dataclass
class ColumnProfile:
    name: str
    dtype: str
    count: int = 0           # non-empty
    missing: int = 0
    missing_pct: float = 0.0
    unique: int = 0
    minimum: str = ""
    maximum: str = ""
    mean: float | None = None
    stdev: float | None = None
    top: list[tuple[str, int]] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)


@dataclass
class TableProfile:
    source: str
    n_rows: int
    n_cols: int
    columns: list[ColumnProfile] = field(default_factory=list)
    sampled: bool = False


def read_table(text: str, sample: int | None = None) -> tuple[list[str], list[list[str]]]:
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        return [], []
    header, body = rows[0], rows[1:]
    truncated = False
    if sample is not None and len(body) > sample:
        body = body[:sample]
        truncated = True
    return header, body, truncated  # type: ignore[return-value]


def _column_dtype(value_types: set[str]) -> tuple[str, bool]:
    """Return (dtype, mixed). Numeric mix is fine; numeric+text is mixed."""
    if not value_types:
        return "empty", False
    if value_types <= {"int"}:
        return "int", False
    if value_types <= _NUMERIC:
        return "float", False
    if value_types <= {"bool"}:
        return "bool", False
    if value_types <= {"date"}:
        return "date", False
    if value_types <= {"str"}:
        return "str", False
    # a genuine mix (e.g. numbers and words in one column)
    numeric = bool(value_types & _NUMERIC)
    nonnumeric = bool(value_types - _NUMERIC)
    base = "str"
    return base, (numeric and nonnumeric)


def profile_table(text: str, *, source: str = "table", sample: int | None = None) -> TableProfile:
    header, body, truncated = read_table(text, sample)
    n_rows = len(body)
    table = TableProfile(source=source, n_rows=n_rows, n_cols=len(header), sampled=truncated)

    for ci, name in enumerate(header):
        values = [(row[ci] if ci < len(row) else "") for row in body]
        nonempty = [v.strip() for v in values if v is not None and v.strip() != ""]
        missing = n_rows - len(nonempty)
        vtypes = {cell_type(v) for v in nonempty}
        dtype, mixed = _column_dtype(vtypes)
        unique = len(set(nonempty))

        col = ColumnProfile(
            name=name or f"col{ci}",
            dtype=dtype,
            count=len(nonempty),
            missing=missing,
            missing_pct=round(100 * missing / n_rows, 1) if n_rows else 0.0,
            unique=unique,
        )

        if dtype in _NUMERIC and nonempty:
            nums = [float(v) for v in nonempty if cell_type(v) in _NUMERIC]
            if nums:
                col.minimum = _fmt_num(min(nums))
                col.maximum = _fmt_num(max(nums))
                col.mean = round(statistics.fmean(nums), 4)
                col.stdev = round(statistics.pstdev(nums), 4) if len(nums) > 1 else 0.0
        else:
            col.top = Counter(nonempty).most_common(5)

        # --- data-quality flags ---
        if col.count == 0:
            col.flags.append("empty")
        if col.count > 0 and unique == 1:
            col.flags.append("constant")
        # an id covers every row with all-distinct int/str values
        if (col.count == n_rows and col.count > 1 and unique == col.count
                and dtype in {"int", "str"}):
            col.flags.append("likely_id")
        if col.missing_pct > 50:
            col.flags.append("high_missing")
        if mixed:
            col.flags.append("mixed_type")
        if (dtype == "str" and col.count >= 20 and "likely_id" not in col.flags
                and unique / col.count > 0.9):
            col.flags.append("high_cardinality")

        table.columns.append(col)
    return table


def _fmt_num(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else str(round(x, 4))
