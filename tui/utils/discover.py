"""Discover PDF bank statements in well-known directories."""

import os
from pathlib import Path


def discover_pdfs(base_dir: Path | None = None) -> list[Path]:
    """
    Find all PDFs in subdirectories whose name contains 'statement' or 'bank' (case-insensitive).

    Resolution order for base_dir:
      1. Explicit argument
      2. BUDGET_STATEMENTS_DIR env var
      3. Project root (3 levels up from this file: tui/utils/discover.py -> project root)
    """
    if base_dir is None:
        env_dir = os.environ.get("BUDGET_STATEMENTS_DIR")
        if env_dir:
            base_dir = Path(env_dir)
        else:
            base_dir = Path(__file__).resolve().parent.parent.parent

    if not base_dir.is_dir():
        return []

    pdfs: list[Path] = []
    for item in sorted(base_dir.iterdir()):
        name_lower = item.name.lower()
        if item.is_dir() and ("statement" in name_lower or "bank" in name_lower):
            pdfs.extend(sorted(item.glob("*.pdf")))
    return pdfs
