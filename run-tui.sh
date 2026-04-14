#!/usr/bin/env bash
# Launch the Household Budget TUI
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/backend"

exec uv run env PYTHONPATH="$SCRIPT_DIR" python -m tui.main "$@"
