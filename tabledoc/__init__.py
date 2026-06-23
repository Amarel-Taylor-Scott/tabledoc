"""tabledoc — profile a CSV into a data-quality report (pure stdlib, no deps)."""

from __future__ import annotations

from .__version__ import __version__
from .profile import ColumnProfile, TableProfile, cell_type, profile_table
from .report import to_dict, to_json, to_markdown

__all__ = [
    "__version__",
    "profile_table", "TableProfile", "ColumnProfile", "cell_type",
    "to_markdown", "to_json", "to_dict",
]
