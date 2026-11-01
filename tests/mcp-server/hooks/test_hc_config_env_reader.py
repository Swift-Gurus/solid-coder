"""
solid-description: Verifies that configuration values from the [llm] section are loaded correctly.
solid-category: unit-test
"""

import unittest
from pathlib import Path

from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server" / "hooks",
    Path(__file__).resolve().parent,
)

from hooks._config_section_stub import ConfigSectionStub
from solid_coder_config_loader import SolidCoderConfigLoader


class TestLlmSectionUsesEnvAwareReader(unittest.TestCase):
    def test_llm_section_loaded_via_read_llm_section(self):
        with ConfigSectionStub(llm={"backend": "local", "host": "http://gpu:9090"}):
            cfg = SolidCoderConfigLoader().load()
        self.assertEqual(cfg.llm.backend, "local")
        self.assertEqual(cfg.llm.host, "http://gpu:9090")


if __name__ == "__main__":
    unittest.main()
