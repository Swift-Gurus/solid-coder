"""Verifies run snapshot resolution at its orchestration boundary."""

import unittest

from testSupport.harness.run.run_snapshot_resolver_fixture import (
    RunSnapshotResolverFixture,
)

"""
solid-name: TestRunSnapshotResolver
solid-category: unit-test
solid-spec: [SPEC-031, SPEC-081]
solid-description: Verifies replay, runtime workflow materialization, and readiness of a consistent run snapshot.
"""


class TestRunSnapshotResolver(unittest.TestCase):
    def test_resolves_run_state_and_ready_steps_from_events_path(self):
        fixture = RunSnapshotResolverFixture()
        params = {"key": "value"}

        snapshot = fixture.sut.resolve("/run/events.jsonl", fixture.flow_def, params)

        self.assertIs(snapshot.run_state, fixture.run_state)
        self.assertEqual(snapshot.ready, [fixture.instance])
        self.assertEqual(snapshot.flow_def.steps, [fixture.runtime_step])
        fixture.replayer.replay.assert_called_once_with("/run/events.jsonl")
        fixture.context_builder.build.assert_called_once_with(params, fixture.run_state)
        fixture.step_resolver.resolve.assert_called_once_with(
            fixture.flow_def, fixture.run_state, fixture.context
        )
        fixture.dag_runner.ready_steps.assert_called_once_with(
            snapshot.flow_def, fixture.run_state, fixture.context
        )
        fixture.aggregate_ready_steps.expand.assert_called_once_with(
            snapshot.flow_def, fixture.run_state, [fixture.instance], fixture.context
        )


if __name__ == "__main__":
    unittest.main()
