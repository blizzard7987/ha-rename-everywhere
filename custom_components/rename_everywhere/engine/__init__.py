"""Search and replace for entity IDs.

Nothing in this package imports Home Assistant. It works on plain text and plain
Python data, so it can be tested in milliseconds and reused outside the integration.
"""

from .dynamic import find_dynamic_warnings
from .ids import is_valid_entity_id, split_entity_id
from .models import Confidence, DynamicWarning, Finding, TreeFinding
from .rewrite import apply_findings, apply_tree_findings, settle_tree_findings
from .scan import scan_text, scan_tree

__all__ = [
    "Confidence",
    "DynamicWarning",
    "Finding",
    "TreeFinding",
    "apply_findings",
    "apply_tree_findings",
    "find_dynamic_warnings",
    "is_valid_entity_id",
    "scan_text",
    "scan_tree",
    "settle_tree_findings",
    "split_entity_id",
]
