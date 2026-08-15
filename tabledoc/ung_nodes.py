"""UNG node adapters for tabledoc: profile tabular data into data-quality reports."""

from __future__ import annotations

import csv
import io
import json
from typing import Any, Dict, List, Optional

from .profile import cell_type, profile_table
from .report import to_json, to_markdown

_TAGS = ["license.mit", "runtime.python", "dependency-free"]


def _records_to_csv(
    records: List[Dict[str, Any]], columns: Optional[List[str]] = None
) -> str:
    """Serialize a list of dicts to CSV text (explicit columns, else first-seen union)."""
    fields: List[str] = list(columns) if columns else []
    if not fields:
        for rec in records:
            for key in rec:
                if key not in fields:
                    fields.append(key)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore",
                            lineterminator="\n")
    writer.writeheader()
    for rec in records:
        writer.writerow({k: ("" if rec.get(k) is None else rec.get(k)) for k in fields})
    return buf.getvalue()


def ung_profile_records(
    records: List[Dict[str, Any]],
    source: str = "records",
    sample: Optional[int] = None,
    columns: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Profile a list of record dicts into a data-quality report plus its Markdown view."""
    table = profile_table(_records_to_csv(records, columns), source=source, sample=sample)
    return {"report": json.loads(to_json(table)), "markdown": to_markdown(table)}


def ung_profile_csv(
    csv_text: str, source: str = "table", sample: Optional[int] = None
) -> Dict[str, Any]:
    """Profile CSV text into a data-quality report plus its Markdown view."""
    table = profile_table(csv_text, source=source, sample=sample)
    return {"report": json.loads(to_json(table)), "markdown": to_markdown(table)}


def ung_cell_type(value: str) -> Dict[str, str]:
    """Infer a single cell value's type (int, float, bool, date, str, or empty)."""
    return {"type": cell_type(value)}


def _port(name: str, type_id: str, description: str) -> Dict[str, str]:
    return {"name": name, "type_id": type_id, "description": description}


def _param(name, value_type, default, required=False, choices=None):
    spec = {"name": name, "value_type": value_type, "default": default, "required": required}
    if choices is not None:
        spec["choices"] = choices
    return spec


def _node(fn, action, capability, summary, inputs, outputs, parameters=()):
    return {
        "fn": fn,
        "id": "amarel.tabledoc." + action,
        "capabilities": [capability],
        "summary": summary,
        "inputs": list(inputs),
        "outputs": list(outputs),
        "parameters": list(parameters),
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": list(_TAGS),
    }


_TEXT = "amarel.types.text"
_JSON = "amarel.types.json-value"
_RECORDS = "amarel.types.records"

NODES = [
    _node(
        ung_profile_records,
        "profile-records",
        "records.profile",
        "Profile a list of record dicts: per-column types, missingness, stats, "
        "and data-quality flags, plus the Markdown report.",
        [_port("records", _RECORDS, "Rows as dicts; the header is the first-seen key union.")],
        [_port("report", _JSON, "Structured profile: rows, cols, per-column stats and flags."),
         _port("markdown", _TEXT, "The rendered Markdown report.")],
        [_param("source", "string", "records"), _param("sample", "integer", None),
         _param("columns", "json", None)],
    ),
    _node(
        ung_profile_csv,
        "profile-csv",
        "records.profile-csv",
        "Profile CSV text: per-column types, missingness, stats, and data-quality flags.",
        [_port("csv_text", _TEXT, "CSV content with a header row.")],
        [_port("report", _JSON, "Structured profile: rows, cols, per-column stats and flags."),
         _port("markdown", _TEXT, "The rendered Markdown report.")],
        [_param("source", "string", "table"), _param("sample", "integer", None)],
    ),
    _node(
        ung_cell_type,
        "infer-cell-type",
        "records.infer-cell-type",
        "Infer a single cell value's type (int, float, bool, date, str, or empty).",
        [_port("value", _TEXT, "A raw cell value.")],
        [_port("type", _JSON, "The inferred type name.")],
    ),
]
