"""
Bank adapter registry.

Maps institution identifiers (uppercase strings) to their BankAdapter implementations.
To add a new bank: import its adapter class and add an entry to ADAPTER_REGISTRY.
"""

from app.adapters.base import (
    BankAdapter,
    DuplicateFileError,
    ParsedStatement,
    ParsedTransaction,
    ScannedPDFError,
    UnsupportedBankError,
    is_scanned_pdf,
    parse_balance_str,
)
from app.adapters.fnb import FNBAdapter

# Registry: maps uppercase institution name to adapter class (D-04)
ADAPTER_REGISTRY: dict[str, type[BankAdapter]] = {
    "FNB": FNBAdapter,
}


def get_adapter(institution: str) -> BankAdapter:
    """
    Return an instantiated BankAdapter for the given institution name.

    Raises UnsupportedBankError if no adapter is registered for the institution.
    """
    key = institution.upper()
    adapter_class = ADAPTER_REGISTRY.get(key)
    if adapter_class is None:
        raise UnsupportedBankError(
            f"No adapter registered for institution '{institution}'. "
            f"Supported institutions: {list(ADAPTER_REGISTRY.keys())}"
        )
    return adapter_class()


__all__ = [
    "ADAPTER_REGISTRY",
    "get_adapter",
    "BankAdapter",
    "FNBAdapter",
    "ParsedStatement",
    "ParsedTransaction",
    "ScannedPDFError",
    "UnsupportedBankError",
    "DuplicateFileError",
    "is_scanned_pdf",
    "parse_balance_str",
]
