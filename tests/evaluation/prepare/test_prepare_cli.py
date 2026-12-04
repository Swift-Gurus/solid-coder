"""Checks the prepare.py entry point exit codes and messages without Docker."""

from pathlib import Path

import pytest
from prepare_sut_builder import PrepareSutBuilder


class TestPrepareCli:
    @pytest.fixture
    def builder(self, tmp_path: Path) -> PrepareSutBuilder:
        return PrepareSutBuilder(tmp_path)

    def test_succeeds_without_manifest_and_creates_no_runtime(
        self, builder: PrepareSutBuilder
    ) -> None:
        result = builder.run_cli("skills/demo", str(builder.copy))

        assert result.returncode == 0
        assert not builder.runtime.exists()

    def test_fails_with_manifest_reason_for_path_outside_repository(
        self, builder: PrepareSutBuilder
    ) -> None:
        builder.with_manifest("../outside")

        result = builder.run_cli("skills/demo", str(builder.copy))

        assert result.returncode == 1
        assert "runtime.txt" in result.stderr

    @pytest.mark.parametrize("arguments", [[], ["only-one"], ["a", "b", "c"]])
    def test_exits_with_usage_for_wrong_argument_count(
        self, builder: PrepareSutBuilder, arguments: list[str]
    ) -> None:
        result = builder.run_cli(*arguments)

        assert result.returncode == 2
        assert "usage" in result.stderr.lower()
