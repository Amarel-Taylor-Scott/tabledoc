# Attribution and Prior Art

`tabledoc` is a clean-room, stdlib-only Python tabular profiler drawing on classic CSV interchange and exploratory data analysis conventions:

1. **RFC 4180 CSV Specification**: Yakov Shafranovich, *"Common Format and MIME Type for Comma-Separated Values (CSV) Files"*, IETF RFC 4180 (2005), parsed via Python's built-in `csv` module.
2. **Automated Tabular Data Profiling**: Informed by open-source exploratory profiling traditions (`ydata-profiling`, `visidata`, `csvstat` / `csvkit`, and Frictionless Table Schema) distilled down to zero-dependency Python stdlib (`csv` + `statistics`).
3. **Summary Statistics & Anomaly Flags**: Uses Python's `statistics` module for deterministic descriptive summaries alongside standard schema-hygiene checks (`constant`, `likely_id`, `high_missing`, `mixed_type`, `high_cardinality`, `empty`).

## Related Open-Source Tools

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) (MIT): Multi-Silo Org Brain workspace generator with bi-temporal CSV/HTML/Markdown table ingestion.
- [Teleion Labs](https://teleionlabs.com/): Free hosted remote MCP Org Brain.

No external library code is vendored in this repository. All source code is MIT-licensed.
