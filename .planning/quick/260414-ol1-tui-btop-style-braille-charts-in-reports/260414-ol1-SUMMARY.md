---
phase: quick
plan: 260414-ol1
subsystem: tui
tags: [tui, charts, plotext, reports, braille, omarchy]
dependency_graph:
  requires: []
  provides: [tui-braille-charts, chart-theme-helper]
  affects: [tui/screens/reports.py, tui/utils/charts.py, tui/utils/theme.py]
tech_stack:
  added: [plotext==5.3.2, textual-plotext==1.0.1]
  patterns: [PlotextPlot widget, apply_omarchy_theme helper, cents_to_rands conversion]
key_files:
  created:
    - tui/utils/charts.py
  modified:
    - tui/screens/reports.py
    - tui/utils/theme.py
    - backend/pyproject.toml
    - backend/uv.lock
decisions:
  - Fetched cash_flow_history once and reused for both the chart and the DataTable to avoid a second DB round-trip
  - Used per-chart try/except so a chart rendering failure never crashes the DataTable below it
  - Scoped results variable at the service level (outside inner try blocks) so DataTable loop is always reachable
metrics:
  duration: ~15 minutes
  completed: 2026-04-14
  tasks_completed: 2
  files_changed: 5
---

# Quick 260414-ol1: TUI btop-style Braille Charts in Reports Summary

**One-liner:** Two braille PlotextPlot charts (cash flow line + category spending bars) themed with Omarchy colors added above the existing DataTable in ReportsScreen.

## Tasks Completed

| # | Name | Commit | Files |
|---|------|--------|-------|
| 1 | Add plotext dependencies and create chart theming helper | a5f457c | backend/pyproject.toml, backend/uv.lock, tui/utils/charts.py |
| 2 | Rewrite ReportsScreen with braille chart widgets | ea5ef39 | tui/screens/reports.py, tui/utils/theme.py |

## What Was Built

### tui/utils/charts.py (new)
A lightweight helper module (~30 lines) providing:
- `apply_omarchy_theme(plt)` -- applies active Omarchy palette (canvas, axes, ticks) to a plotext instance and returns the full colors dict for the caller to use on data series
- `cents_to_rands(cents)` -- converts integer cents to float Rands for chart axes

### tui/screens/reports.py (rewritten)
ReportsScreen now renders three stacked widgets:
1. `#cashflow-chart` PlotextPlot -- green income line vs red expenses line, braille marker, last 6 months with abbreviated month labels on the x-axis
2. `#category-chart` PlotextPlot -- horizontal bar chart of top 8 spending categories this month, accent-colored bars (btop aesthetic)
3. DataTable -- existing monthly summary table (Month / Income / Expenses / Net)

Empty database: each chart shows a placeholder text string instead of a broken chart. All chart rendering is wrapped in try/except so failures are silent and the DataTable always renders.

### tui/utils/theme.py (modified)
Added two CSS rules to `generate_tcss()`:
- `#cashflow-chart { height: 14; background: {bg}; }`
- `#category-chart { height: 12; background: {bg}; }`

### backend/pyproject.toml (modified)
Added `plotext>=5.3` and `textual-plotext>=1.0` to the dependencies list.

## Decisions Made

- **Single DB query for cash flow:** `get_cash_flow_history(months=6)` called once; the same `results` list is reused by the cash flow chart and the DataTable. Avoids a redundant query.
- **Per-chart try/except:** Chart rendering failures (e.g., plotext API mismatch) are caught silently. The DataTable is populated in the outer try block so it always shows even if both charts fail.
- **Variable scoping fix:** `results` is assigned before the inner chart try blocks so the DataTable loop at the end of `on_mount` always has the reference regardless of chart outcomes.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Variable scoping: `results` defined before inner try blocks**
- **Found during:** Task 2 implementation review
- **Issue:** Plan structure would have defined `results` inside the cash flow chart try block, making it unavailable to the DataTable loop below
- **Fix:** Moved `results = service.get_cash_flow_history(months=6)` to the outer try block before any inner chart try/except
- **Files modified:** tui/screens/reports.py
- **Commit:** ea5ef39

**2. [Rule 3 - Blocking] PYTHONPATH required for verification**
- **Found during:** Task 1 verification
- **Issue:** Plan verification command ran `cd backend && uv run python -c "from tui.utils.charts import ..."` without the PYTHONPATH needed for tui/ to resolve — failed with ModuleNotFoundError
- **Fix:** Added `PYTHONPATH=/home/slade/Documents/shared/Personal/Life/Budget` to the verification command (matches run-tui.sh)
- **Files modified:** None (verification environment fix only)

## Known Stubs

None. Charts use live data from ReportingService; empty states show explicit placeholder text.

## Verification

Import check:
```
cd backend && PYTHONPATH=.. uv run python -c "from tui.screens.reports import ReportsScreen; print('OK')"
```

Structural checks (all pass):
- PlotextPlot imported and instantiated
- #cashflow-chart and #category-chart widget IDs present
- apply_omarchy_theme called on each chart
- get_budget_vs_actual called for category data

## Self-Check: PASSED

- tui/utils/charts.py: FOUND
- tui/screens/reports.py: FOUND (rewritten)
- tui/utils/theme.py: FOUND (modified)
- backend/pyproject.toml: FOUND (modified)
- Commit a5f457c: FOUND
- Commit ea5ef39: FOUND
