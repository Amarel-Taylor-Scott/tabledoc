"""Render a TableProfile as a Markdown report or JSON."""

from __future__ import annotations

import json
from dataclasses import asdict

from .profile import TableProfile

_FLAG_EMOJI = {
    "empty": "⬜ empty",
    "constant": "🧊 constant",
    "likely_id": "🔑 id?",
    "high_missing": "🕳️ >50% missing",
    "mixed_type": "⚠️ mixed types",
    "high_cardinality": "🎲 high cardinality",
}


def to_dict(table: TableProfile) -> dict:
    return {
        "source": table.source,
        "rows": table.n_rows,
        "cols": table.n_cols,
        "sampled": table.sampled,
        "columns": [asdict(c) for c in table.columns],
    }


def to_json(table: TableProfile) -> str:
    return json.dumps(to_dict(table), indent=2)


def _summary(c) -> str:
    if c.mean is not None:
        return f"min {c.minimum} · max {c.maximum} · μ {c.mean} · σ {c.stdev}"
    if c.top:
        return ", ".join(f"{v}×{n}" for v, n in c.top[:3])
    return "—"


def to_markdown(table: TableProfile) -> str:
    out: list[str] = []
    out.append(f"# 📋 tabledoc — `{table.source}`\n")
    note = " (sampled)" if table.sampled else ""
    out.append(f"**{table.n_rows} rows{note} · {table.n_cols} columns**\n")

    flagged = [c for c in table.columns if c.flags]
    if flagged:
        out.append("## Data-quality flags\n")
        for c in flagged:
            tags = ", ".join(_FLAG_EMOJI.get(f, f) for f in c.flags)
            out.append(f"- **{c.name}** — {tags}")
        out.append("")

    out.append("## Columns\n")
    out.append("| Column | Type | Missing | Unique | Summary | Flags |")
    out.append("|--------|------|---------|--------|---------|-------|")
    for c in table.columns:
        flags = ", ".join(c.flags) if c.flags else ""
        out.append(f"| {c.name} | {c.dtype} | {c.missing_pct}% | {c.unique} | "
                   f"{_summary(c)} | {flags} |")
    out.append("")
    return "\n".join(out)
