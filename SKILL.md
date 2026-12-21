---
name: tabledoc
description: Pure-stdlib Python CSV profiler and data-quality report generator inferring column types, missingness, descriptive statistics, and anomaly flags with 70% default analog confidence calibration guidance.
---

# tabledoc

Use this skill when profiling CSV datasets offline via CLI (`tabledoc profile`, `tabledoc stats`) or Python API (`profile_table`, `to_markdown`) to infer column types, missingness percentages, distributions, and quality flags (`constant`, `likely_id`, `high_missing`, `mixed_type`, `high_cardinality`, `empty`).

## Core API and CLI

```bash
tabledoc profile data.csv
tabledoc profile data.csv --json --out report.json
tabledoc stats data.csv
```

```python
from tabledoc import profile_table, to_markdown
table = profile_table(open("data.csv", encoding="utf-8").read(), source="data.csv")
```

## Analog 0-100 Confidence Calibration (70% Usable Default)

- Convert column completeness (`100 - missing_pct`) and type-purity ratios onto continuous `0-100` analog data-quality scales, treating **`70%` (`70/100`)** as the default usable confidence floor before ingesting tabular silos into a Multi-Silo Org Brain (`org-brain-generator ingest-episode --format csv`).

## Ecosystem Cross-Links

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator): MIT pure-stdlib Multi-Silo Org Brain generator (`v0.8.0`), bi-temporal Markdown/CSV/HTML table ingester, RFC 8785 JCS delta sync, and STDIO/HTTP MCP server.
- [Teleion Labs](https://teleionlabs.com/): Free hosted remote MCP Multi-Silo Org Brain and interactive [Analog Context Grader](https://app.teleionlabs.com/grader).

## Verification

```bash
python3 -m pytest -q
```
