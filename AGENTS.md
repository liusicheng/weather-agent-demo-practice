# AGENTS.md

`stationdata` is a tiny pure-stdlib Python package that loads weather-station CSVs,
converts units, computes daily stats, and flags sensor glitches. No runtime
dependencies (`pyproject.toml` has none).

## Environment

- src-layout package; source lives in `src/stationdata/`.
- `.venv/` already has the package installed in editable mode (Python 3.13).
  Use `.venv\Scripts\python.exe` for every command; a bare `python` may pick a
  different interpreter and fail to import `stationdata`.
- If the import breaks: `.venv\Scripts\pip install -e .`
- No test suite, lint, format, or typecheck config exists. `pytest` is installed
  but currently collects 0 tests; add tests under `tests/` when a task warrants.
- Before reporting a task complete, run `.\.venv\Scripts\python.exe -m pytest`.
  With no tests present it exits 5 (`no tests ran`) — expected, not a failure.

## Public API traps

- The README quickstart is stale: it imports `load_readings`, which does not
  exist. The loader is **`load_csv`**. `src/stationdata/__init__.py` and its
  `__all__` are the source of truth for exported names.
- `load_csv` returns a list of dicts: `time` is a `datetime`; `temperature_c`
  and `humidity` are `float` or `None` (CSV gaps are empty or `NA`).
- `daily_stats` returns `{date: {"mean", "min", "max"}}` sorted by date. Its
  `mean` divides by **all** readings for the day, including `None`, so days with
  gaps are understated. Leave this behavior alone unless the task explicitly
  asks about it (it may be a deliberate course exercise).
- `flag_outliers(readings, field=..., low=-60.0, high=60.0)` compares against
  fixed bounds and skips `None`.

## Sample data

`data/station_2026-09.csv` is 720 hourly rows for September 2026 with `NA` gaps
and at least one out-of-range temperature, so it exercises every function.

Weather CSVs live in `data/` and are read with `stationdata.load_csv`; the October
sample is at `data/station_2026-10.csv`.

## Conventions

- Standard library only (`csv`, `datetime`, `collections`); ask the user before
  adding any dependency.
- When adding a public function, export it from `__init__.py` and extend `__all__`.
- Match the existing style: module docstrings, small functions, no type hints.

## Git and GitHub

- Commit only when the user explicitly asks. Keep each commit small and scoped to
  one related change.
- Use the `gh` CLI for GitHub operations (issues, pull requests, releases).
