"""Checks skill preparation copies runtime files and smoke-tests the image."""

import json
from pathlib import Path

import pytest
from eval_prepare.prepare_error import PrepareError
from prepare_sut_builder import PrepareSutBuilder


class TestSkillPreparer:
    @pytest.fixture
    def builder(self, tmp_path: Path) -> PrepareSutBuilder:
        return PrepareSutBuilder(tmp_path)

    def test_does_nothing_without_manifest(self, builder: PrepareSutBuilder) -> None:
        builder.make().prepare()

        assert not builder.runtime.exists()
        assert builder.container.built_contexts == []

    def test_copies_only_git_visible_files_of_listed_paths(
        self, builder: PrepareSutBuilder
    ) -> None:
        builder.with_tracked_file("mcp-server/a.py")
        builder.with_repository_file("mcp-server/sub/untracked.py")
        builder.with_repository_file("mcp-server/ignored.txt")
        builder.with_repository_file("other/skipped.py")
        builder.with_tracked_file("requirements-runtime.txt")
        builder.with_manifest(
            "# header", "mcp-server  # code", "", "requirements-runtime.txt"
        )

        builder.make().prepare()

        copied = sorted(
            str(path.relative_to(builder.runtime))
            for path in builder.runtime.rglob("*")
            if path.is_file()
        )
        assert copied == [
            "mcp-server/a.py",
            "mcp-server/sub/untracked.py",
            "requirements-runtime.txt",
        ]

    @pytest.mark.parametrize(
        "entry", ["/etc/passwd", "../outside", "a/../../outside", "missing"]
    )
    def test_rejects_invalid_paths(
        self, builder: PrepareSutBuilder, entry: str
    ) -> None:
        builder.with_tracked_file("mcp-server/a.py")
        builder.with_manifest("mcp-server", entry)

        with pytest.raises(PrepareError, match="runtime.txt"):
            builder.make().prepare()
        assert builder.container.built_contexts == []

    def test_rejects_symlink_resolving_outside_repository(
        self, builder: PrepareSutBuilder, tmp_path: Path
    ) -> None:
        outside = tmp_path / "outside"
        outside.mkdir()
        (outside / "f.py").write_text("x")
        (builder.repository / "link").symlink_to(outside)
        builder.with_manifest("link")

        with pytest.raises(PrepareError, match="outside"):
            builder.make().prepare()

    def test_smoke_test_builds_runs_and_removes_image(
        self, builder: PrepareSutBuilder
    ) -> None:
        builder.with_tracked_file("mcp-server/a.py").with_manifest("mcp-server")

        builder.make().prepare()

        assert builder.container.built_contexts == [builder.environment]
        methods = [
            json.loads(line).get("method")
            for line in builder.container.run_inputs[0].splitlines()
        ]
        assert methods == ["initialize", "notifications/initialized", "tools/call"]
        assert builder.container.removed_images == ["fake-image"]

    @pytest.mark.parametrize(
        "output",
        [
            "",
            json.dumps({"jsonrpc": "2.0", "id": 1, "result": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "error": {"message": "boom"}})
            + "\n"
            + json.dumps({"jsonrpc": "2.0", "id": 1, "result": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 1, "result": {}})
            + "\n"
            + json.dumps(
                {"jsonrpc": "2.0", "id": 2, "result": {"isError": True, "content": []}}
            ),
        ],
    )
    def test_smoke_test_fails_on_bad_replies_and_still_removes_image(
        self, builder: PrepareSutBuilder, output: str
    ) -> None:
        builder.with_tracked_file("mcp-server/a.py").with_manifest("mcp-server")
        builder.with_container_output(output)

        with pytest.raises(PrepareError, match="smoke test"):
            builder.make().prepare()
        assert builder.container.removed_images == ["fake-image"]

    def test_build_failure_is_reported(self, builder: PrepareSutBuilder) -> None:
        builder.with_tracked_file("mcp-server/a.py").with_manifest("mcp-server")
        builder.with_build_failure("docker build failed: nope")

        with pytest.raises(PrepareError, match="docker build failed"):
            builder.make().prepare()
