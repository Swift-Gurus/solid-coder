"""Verifies one prospective workflow review contract."""

from importlib import import_module

WorkflowHealthCheckerFixture = import_module(
    "testSupport.mcp-server.hooks.workflow_health_checker_fixture"
).WorkflowHealthCheckerFixture


"""
solid-name: TestWorkflowHealthChecker
solid-category: unit-test
solid-description: Verifies prospective review coordination.
"""


class TestWorkflowHealthChecker(WorkflowHealthCheckerFixture):
    __test__ = True

    def test_returns_assessed_terminal_result_with_source_verification_audit(
        self,
    ) -> None:
        result = self.sut.check(
            content="struct NewFeature {}",
            path="/project/Sources/NewFeature.swift",
            language="Swift",
            parent_session_id="parent-session",
        )

        self.assertIs(result, self.outcome)
        self.runner_factory.make.assert_called_once_with("gate-run")
        self.introductions.execute.assert_called_once_with(self.review_input.target)
        self.input_builder.build.assert_called_once_with(
            "struct NewFeature {}",
            "/project/Sources/NewFeature.swift",
            None,
        )
        self.flow.flow_start.assert_called_once_with(
            "solid-gate-on-write",
            params=self.review_input.model_dump(mode="json"),
            isolated=True,
        )
        self.renderer.render_start.assert_called_once_with(
            self.flow.flow_start.return_value
        )
        self.runner.run.assert_called_once()
        prompt = self.runner.run.call_args.args[0]
        self.assertEqual(prompt.count("struct NewFeature {}"), 1)
        self.assertTrue(prompt.startswith("# spawned-by: parent-session\n"))
        self.assertIn("/project/Sources/NewFeature.swift", prompt)
        self.assertIn("first ready review step", prompt)
        self.assertIn("The server has already started the isolated review run", prompt)
        self.assertTrue(prompt.endswith(self.continuation_builder.build("gate-run")))
        self.runner.run.assert_called_once_with(prompt, timeout=321)
        self.flow.flow_status.assert_called_once_with("gate-run")
        self.result_reader.read.assert_called_once_with("gate-run")
        self.assessor.assess.assert_called_once_with(self.review_result, self.proof)
        self.logger.log.assert_called_once_with(
            f"gate_review_outcome run_id=gate-run {self.outcome.model_dump_json()}"
        )
