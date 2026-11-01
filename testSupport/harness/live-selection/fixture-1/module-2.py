"""Fast-test fixture that records execution without a model call."""

from pathlib import Path


def test_fast_case():
    (Path.cwd() / "fast-ran").touch()
