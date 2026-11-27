"""Reads source coverage from the canonical multi-file fixture."""

from pathlib import Path

from testSupport.harness.live_review.gate.live_gate_context import LiveGateContext

"""
solid-name: GateFixtureSourceInventory
solid-category: unit-test
solid-description: Reads the primary source and supporting context expected in an isolated gate fixture.
"""


class GateFixtureSourceInventory:
    def read(self, case: LiveGateContext) -> dict[Path, str]:
        expected = {case.project.review_target: case.FIXTURE.read_text()}
        for name, directory in (
            ("shared", case.FIXTURE.parent.parent / "support"),
            ("fixture", case.FIXTURE.parent / "support"),
        ):
            for source in directory.rglob("*.swift"):
                staged = (
                    case.project.root
                    / "Sources/Support"
                    / name
                    / source.relative_to(directory)
                )
                expected[staged] = source.read_text()
        return expected
