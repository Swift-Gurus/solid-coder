import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from harness.flow.flow_def import FlowDef
from harness.rule.rule_execution_instances_resolver_factory import (
    RuleExecutionInstancesResolverFactory,
)
from harness.run.run_state import RunState

"""
solid-name: TestRuleExecutionInstancesResolverFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies the built rule execution instances resolver finds no finalizable executions in a workflow that declares no review rule.
"""


class TestRuleExecutionInstancesResolverFactory(unittest.TestCase):
    def test_built_resolver_finds_no_instances_in_a_rule_free_flow(self) -> None:
        resolver = RuleExecutionInstancesResolverFactory().make(Mock())

        instances = resolver.resolve(
            FlowDef(name="plain", max_turns=1, steps=[]),
            RunState(completed={}, running=[], turn_count=0, status="running"),
            "root",
        )

        self.assertEqual(instances, [])


if __name__ == "__main__":
    unittest.main()
