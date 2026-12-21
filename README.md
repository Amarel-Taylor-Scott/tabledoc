# 📋 tabledoc

[![CI](https://github.com/Amarel-Taylor-Scott/tabledoc/actions/workflows/ci.yml/badge.svg)](https://github.com/Amarel-Taylor-Scott/tabledoc/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Profile a CSV into a data-quality report — types, missingness, stats, and flags.**

Point `tabledoc` at a CSV and get a fast, honest first look: each column's inferred
type, how missing it is, basic stats or top values, and **data-quality flags**
(constant columns, likely IDs, >50% missing, mixed types, high cardinality). It's
the "what am I even looking at?" pass you want before modeling a dataset.

Pure-stdlib (`csv` + `statistics`) — **no dependencies, no network**.

## Install

```bash
pip install -e .
```

## Quick start

```bash
tabledoc profile data.csv                 # Markdown report (default)
tabledoc profile data.csv --json --out report.json
cat data.csv | tabledoc profile -         # stdin
tabledoc profile big.csv --sample 5000    # profile the first N rows
tabledoc stats data.csv                   # quick counts
```

Example (`tabledoc profile examples/sample.csv`):

```markdown
# 📋 tabledoc — `sample.csv`
**5 rows · 8 columns**

## Data-quality flags
- **id** — 🔑 id?
- **constant** — 🧊 constant
- **note** — 🧊 constant, 🕳️ >50% missing

## Columns
| Column | Type  | Missing | Unique | Summary                          | Flags |
| id     | int   | 0.0%    | 5      | min 1 · max 5 · μ 3.0 · σ 1.41    | likely_id |
| age    | int   | 20.0%   | 4      | min 22 · max 40 · μ 29.25         |  |
| city   | str   | 0.0%    | 3      | NYC×3, LA×1, SF×1                 |  |
```

## What it computes

- **Type** per column: `int`, `float`, `bool`, `date`, `str` (inferred by sampling values).
- **Missing** count & percent.
- **Unique** count.
- Numeric columns: **min / max / mean / stdev**.
- Categorical columns: **top values**.

### Flags

| Flag | Meaning |
|------|---------|
| `constant` | only one distinct value |
| `likely_id` | covers every row with all-distinct int/str values |
| `high_missing` | more than 50% missing |
| `mixed_type` | numbers and non-numbers in one column |
| `high_cardinality` | nearly all values distinct (large text columns) |
| `empty` | no non-empty values |

## Use it as a library

```python
from tabledoc import profile_table, to_markdown

table = profile_table(open("data.csv", encoding="utf-8").read(), source="data.csv")
print(to_markdown(table))
for col in table.columns:
    print(col.name, col.dtype, f"{col.missing_pct}% missing", col.flags)
```

## Analog 0-100 Calibration and Multi-Silo Org Brain Integration

- Treat column completeness and type consistency as continuous `0-100` analog data-quality readings (`70%` default usable confidence floor) before ingesting CSV silos into a Multi-Silo Org Brain.
- **[org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)** (MIT): Pure-stdlib Multi-Silo Org Brain workspace generator (`v0.8.0`) with bi-temporal CSV/Markdown/HTML table ingest, `0-100` analog contention scoring, RFC 8785 JCS delta sync, and STDIO/HTTP MCP server.
- **[Teleion Labs](https://teleionlabs.com/)**: Free hosted remote MCP Org Brain with vector search, knowledge graphs, and interactive [Analog Context Grader](https://app.teleionlabs.com/grader).
- See [SKILL.md](SKILL.md), [llms.txt](llms.txt), and [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md) for agent integration and references.

## License

[MIT](LICENSE) © Amarel Taylor Scott.
