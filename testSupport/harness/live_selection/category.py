"""Classifies live-test entry points without importing them."""

import ast
from pathlib import Path

CATEGORIES = {"live_gate", "live_rule_debug", "live_protocol_debug", "live_benchmark"}
PRODUCTION_STOP_CASE_ID = "stop:production-child"


def category_of(path: Path) -> str | None:
    if path.suffix != ".py" or not path.name.startswith("test_"):
        return None
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "pytestmark"
            for target in node.targets
        ):
            names = {
                part.attr
                for part in ast.walk(node.value)
                if isinstance(part, ast.Attribute)
            }
            matches = names & CATEGORIES
            if len(matches) == 1 and "live" in names:
                return next(iter(matches))
    return None
