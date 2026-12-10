import unittest
from pathlib import Path

from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server" / "hooks",
    Path(__file__).resolve().parent,
)

from hooks.write_gate_toggle_runner import WriteGateToggleRunner
from llm_config import LlmConfig
from solid_coder_config import SolidCoderConfig

"""
solid-name: TestDefaultToggleAcrossBackends
solid-category: unit-test
solid-description: Verifies the pre-write gate skips review by default for every LLM backend when the write-review toggle is not configured.
"""


class TestDefaultToggleAcrossBackends(unittest.TestCase):
    def setUp(self) -> None:
        self.runner = WriteGateToggleRunner()

    def test_skips_review_by_default_for_every_backend(self):
        for backend in ("claude", "local", "codex"):
            with self.subTest(backend=backend):
                config = SolidCoderConfig(llm=LlmConfig(backend=backend))
                code, out, health_check, frontmatter_fix = self.runner.run(config)
                health_check.assert_not_called()
                frontmatter_fix.assert_not_called()
                self.assertEqual((code, out), (0, ""))


if __name__ == "__main__":
    unittest.main()
