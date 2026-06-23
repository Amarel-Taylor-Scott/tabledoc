"""Offline tests — type inference, stats, flags, render. No network."""

from __future__ import annotations

import json
from pathlib import Path

from tabledoc import cell_type, profile_table, to_json, to_markdown

CSV = (Path(__file__).resolve().parent.parent / "examples" / "sample.csv").read_text(encoding="utf-8")


def _cols(table):
    return {c.name: c for c in table.columns}


def test_cell_type():
    assert cell_type("42") == "int"
    assert cell_type("3.5") == "float"
    assert cell_type("true") == "bool"
    assert cell_type("2025-01-01") == "date"
    assert cell_type("NYC") == "str"


def test_type_inference():
    cols = _cols(profile_table(CSV))
    assert cols["id"].dtype == "int"
    assert cols["age"].dtype == "int"
    assert cols["city"].dtype == "str"
    assert cols["score"].dtype == "float"
    assert cols["active"].dtype == "bool"
    assert cols["joined"].dtype == "date"


def test_missing_pct():
    cols = _cols(profile_table(CSV))
    assert cols["age"].missing == 1 and cols["age"].missing_pct == 20.0
    assert cols["note"].missing_pct == 80.0


def test_numeric_stats():
    cols = _cols(profile_table(CSV))
    sc = cols["score"]
    assert sc.mean is not None
    assert sc.minimum == "2.1" and sc.maximum == "5"


def test_flags():
    cols = _cols(profile_table(CSV))
    assert "likely_id" in cols["id"].flags
    assert "constant" in cols["constant"].flags
    assert "high_missing" in cols["note"].flags


def test_mixed_type_flag():
    csv = "a,b\n1,x\n2,y\nthree,z\n"  # column a mixes ints and a word
    cols = _cols(profile_table(csv))
    assert "mixed_type" in cols["a"].flags


def test_sample_limits_rows():
    table = profile_table(CSV, sample=2)
    assert table.n_rows == 2 and table.sampled is True


def test_render_markdown_and_json():
    table = profile_table(CSV)
    md = to_markdown(table)
    assert "# 📋 tabledoc" in md
    assert "Data-quality flags" in md
    assert "| Column | Type |" in md
    data = json.loads(to_json(table))
    assert data["rows"] == 5 and data["cols"] == 8
    assert any(c["name"] == "id" for c in data["columns"])
