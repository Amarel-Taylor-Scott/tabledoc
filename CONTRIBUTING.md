# Contributing

Thanks for helping improve **tabledoc**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # runs fully offline on a bundled CSV fixture
```

## Where things live

- **Type inference / profiling / flags** -> `tabledoc/profile.py`
- **Rendering (md/json)** -> `tabledoc/report.py`
- **CLI** -> `tabledoc/cli.py`

Keep it **dependency-free** (csv + statistics only). New flags should come with a
test on the fixture.

## Quality bar

- Add/extend tests in `tests/`; `pytest -q` passes.
- `python -m compileall tabledoc` is clean.
