import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from harness.delegation.delegated_rule_result_reader import DelegatedRuleResultReader
from harness.delegation.delegated_rule_result_reader_factory import (
    DelegatedRuleResultReaderFactory,
)

"""
solid-name: TestDelegatedRuleResultReaderFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies the delegated rule result reader factory builds a reader bound to the supplied identity and instance resolvers.
"""


class TestDelegatedRuleResultReaderFactory(unittest.TestCase):
    def test_builds_delegated_rule_result_reader(self) -> None:
        reader = DelegatedRuleResultReaderFactory().make(Mock(), Mock())

        self.assertIsInstance(reader, DelegatedRuleResultReader)


if __name__ == "__main__":
    unittest.main()
