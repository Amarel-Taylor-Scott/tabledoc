# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-06-22

### Added
- CSV profiler: per-column type inference (int/float/bool/date/str), missingness,
  unique counts, numeric stats, and categorical top values.
- Data-quality flags: constant, likely_id, high_missing, mixed_type,
  high_cardinality, empty.
- Markdown report + JSON; CLI `profile` (--md/--json/--sample), `stats`, `version`.
- Pure-stdlib (csv + statistics), 8 offline tests + CI.
