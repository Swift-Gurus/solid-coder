"""Loads the release smoke entry point for script tests."""

import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "release_smoke",
    (Path(__file__).resolve().parents[2] / "scripts") / "release-smoke.py",
)
assert SPEC is not None and SPEC.loader is not None
SMOKE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SMOKE)
