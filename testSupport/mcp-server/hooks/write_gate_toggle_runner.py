from unittest.mock import patch

from hooks._gate_fixtures import FM, HC, LONG_SWIFT, call_main, event
from solid_coder_config import SolidCoderConfig

"""
solid-name: WriteGateToggleRunner
solid-category: unit-test
solid-description: Executes a pre-write review scenario under a given project configuration so tests can assert whether the write-review toggle let the review run.
"""


class WriteGateToggleRunner:
    def run(self, config: SolidCoderConfig) -> tuple:
        with (
            patch("hc_config.SolidCoderConfigLoader.load", return_value=config),
            patch(HC, return_value=[]) as health_check,
            patch(FM) as frontmatter_fix,
        ):
            code, out = call_main(event("Write", "/src/Foo.swift", LONG_SWIFT))
        return code, out, health_check, frontmatter_fix
