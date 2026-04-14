---
phase: quick
plan: 260414-o5v
subsystem: tui
tags: [tui, theme, duplicate-handling, ux]
dependency_graph:
  requires: []
  provides: [tui/utils/theme.py, run-tui.sh]
  affects: [tui/main.py, tui/screens/accounts.py, tui/budget.tcss]
tech_stack:
  added: []
  patterns: [omarchy-theme-detection, dynamic-tcss-generation, theme-aware-rich-markup]
key_files:
  created:
    - tui/utils/theme.py
    - run-tui.sh
  modified:
    - tui/main.py
    - tui/screens/accounts.py
    - tui/budget.tcss
decisions:
  - "Parse colors.toml manually (no external TOML library) to avoid adding a dependency"
  - "Store theme colors on AccountsScreen instance in on_mount to avoid re-reading files per import"
  - "Use FALLBACK_COLORS (Ristretto) when Omarchy files are absent so TUI always has valid colors"
metrics:
  duration: "~8 minutes"
  completed: "2026-04-14"
  tasks: 2
  files_created: 2
  files_modified: 3
---

# Quick Task 260414-o5v Summary

## One-liner

Dynamic Omarchy theme loading via colors.toml + theme-aware Rich markup in import log with descriptive duplicate messaging and a one-command run-tui.sh launcher.

## Tasks Completed

| # | Task | Commit | Files |
|---|------|--------|-------|
| 1 | Omarchy theme loader and dynamic TCSS generation | 5ecb88a | tui/utils/theme.py, tui/main.py, tui/budget.tcss |
| 2 | Graceful duplicate handling, theme colors, launcher | b9e03a7 | tui/screens/accounts.py, run-tui.sh |

## What Was Built

### Task 1: Omarchy Theme Loader

`tui/utils/theme.py` provides two public functions:

- `get_omarchy_colors()` — reads `~/.config/omarchy/current/theme.name` then parses the corresponding `colors.toml`. Returns a dict with all color keys. Falls back to `FALLBACK_COLORS` (Ristretto palette) if any file is missing.
- `generate_tcss(colors)` — maps Omarchy color semantics to Textual widget styles and returns a complete TCSS string. All sizing uses `1fr` for DataTable, TabbedContent, and TabPane so the TUI fills the full terminal height.

`tui/main.py` now sets `CSS = generate_tcss(get_omarchy_colors())` at class definition time instead of `CSS_PATH = "budget.tcss"`. `budget.tcss` is kept as a static reference with a legacy comment.

### Task 2: Graceful Duplicate Handling

`tui/screens/accounts.py` improvements:

- Theme colors loaded once in `on_mount` and stored as `self._colors`; all Rich markup uses theme hex values instead of hardcoded Ristretto colors
- Import success messages now have three variants:
  - Mixed result: "N added, M duplicates skipped" (skipped count in yellow)
  - All duplicates: "all N transactions already imported" (yellow warning icon)
  - Clean import: "N added" (green tick)
- File-level duplicate (`DuplicateFileError`) message improved to "already imported (identical file)"
- Batch summary line at end of multi-file import shows aggregate totals

`run-tui.sh` at project root:
- `cd` into `backend/` so `uv run` picks up the right pyproject.toml
- Sets `PYTHONPATH` to project root so both `tui.*` and `app.*` imports resolve
- Uses `exec` for clean signal handling
- Passes `"$@"` for any extra arguments

## Decisions Made

1. Manual TOML parsing in `get_omarchy_colors()` — the colors.toml format is simple (`key = "value"` per line) so a manual parser avoids adding a TOML library dependency.
2. Colors stored on `self._colors` in `on_mount` — avoids re-reading the theme files on every import worker invocation.
3. `FALLBACK_COLORS` constant — ensures the TUI always has valid colors even on systems without Omarchy installed.

## Deviations from Plan

None — plan executed exactly as written.

## Known Stubs

None.

## Self-Check: PASSED

- tui/utils/theme.py: FOUND
- run-tui.sh: FOUND
- tui/main.py CSS = generate_tcss: FOUND
- tui/screens/accounts.py theme-aware markup: FOUND
- Commits 5ecb88a and b9e03a7: FOUND
