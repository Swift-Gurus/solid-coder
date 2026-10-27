"""
solid-name: test_flow_harness_integration
solid-category: unit-test
solid-spec: [SPEC-031, SPEC-027, SPEC-035]
solid-description: Integration test validating end-to-end workflow execution, package resources, process steps, includes, snapshots, and attempts exhaustion.
"""

from __future__ import annotations

import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[3]) / "mcp-server"))

from harness.run.flow_run_orchestrator import FlowRunOrchestrator
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver

_LINEAR_FLOW_YAML = textwrap.dedent("""    name: linear_3_step
    max_turns: 10
    steps:
      - id: step_one
        prompt: Do step one
      - id: step_two
        prompt: Do step two
        depends_on: [step_one]
      - id: step_three
        prompt: Do step three
        depends_on: [step_two]
""")


class StubCommandAllowlistResolver:
    def __init__(self, executables: list[str]) -> None:
        self._executables = executables

    def resolve(self) -> list[str]:
        return self._executables


class FlowHarnessTestBuild(unittest.TestCase):
    """Base class assembling the full production wiring against a temp runs directory."""

    def _build(
        self, tmpdir: str, command_allowlist_resolver=None, session_reader=None
    ) -> FlowRunOrchestrator:
        base_dir_resolver = RunsBaseDirResolver(project_dir_fn=lambda: Path(tmpdir))
        return FlowRunOrchestratorFactory(
            base_dir_resolver=base_dir_resolver,
            plugin_root=Path(tmpdir),
            command_allowlist_resolver=command_allowlist_resolver,
            session_reader=session_reader,
        ).build()


class TestFlowHarnessIntegration(FlowHarnessTestBuild):
    def setUp(self):
        self._tmpdir = tempfile.mkdtemp()
        self.runs_dir = Path(self._tmpdir) / "runs"
        self.runs_dir.mkdir(parents=True)

        self._flow_file = Path(self._tmpdir) / "linear_3_step.yaml"
        self._flow_file.write_text(_LINEAR_FLOW_YAML)

        self.sut = self._build(self._tmpdir)

    def test_flow_start_to_done_completes_three_step_linear_flow(self):
        start_result = self.sut.flow_start(str(self._flow_file))

        self.assertTrue(len(start_result.steps) >= 1)
        run_id = start_result.run_id
        run_dir = self.runs_dir / run_id

        outputs = {s.instance_id: {} for s in start_result.steps}
        next1 = self.sut.flow_next(outputs)
        outputs = {s.instance_id: {} for s in next1.steps}
        next2 = self.sut.flow_next(outputs)
        outputs = {s.instance_id: {} for s in next2.steps}
        final = self.sut.flow_next(outputs)

        self.assertEqual(final.status, "done")

        active_json = self.runs_dir / "active.json"
        self.assertFalse(active_json.exists())

        self.assertTrue((run_dir / "workflow.yaml").exists())
        self.assertTrue((run_dir / "run-metadata.json").exists())

        events_path = run_dir / "events.jsonl"
        self.assertTrue(events_path.exists())
        lines = events_path.read_text().strip().splitlines()
        events = [json.loads(line) for line in lines]
        event_types = [e["event"] for e in events]

        self.assertIn("run_started", event_types)
        self.assertIn("run_completed", event_types)
        self.assertEqual(event_types.count("step_completed"), 3)
        self.assertEqual(event_types.count("session_step_recorded"), 3)
        self.assertEqual(event_types.count("turn_counted"), 3)

    def test_false_workflow_condition_completes_without_executing_steps(self):
        flow_file = Path(self._tmpdir) / "conditional.yaml"
        flow_file.write_text(
            textwrap.dedent("""
            name: conditional
            when:
              ref: "{{params.enabled}}"
              equals: true
            steps:
              - id: review
                prompt: Never execute
        """)
        )

        result = self.sut.flow_start(
            str(flow_file),
            params={"enabled": False},
        )

        self.assertEqual(result.status, "done")
        self.assertEqual(result.steps, [])
        events_path = self.runs_dir / result.run_id / "events.jsonl"
        events = [
            json.loads(line) for line in events_path.read_text().strip().splitlines()
        ]
        event_types = [event["event"] for event in events]
        self.assertEqual(event_types.count("workflow_condition_evaluated"), 1)
        self.assertEqual(event_types.count("run_completed"), 1)
        self.assertNotIn("step_started", event_types)
        self.assertNotIn("step_completed", event_types)
        self.assertNotIn("turn_counted", event_types)

    def test_true_workflow_condition_is_not_reevaluated_after_flow_next(self):
        flow_file = Path(self._tmpdir) / "conditional.yaml"
        flow_file.write_text(
            textwrap.dedent("""
            name: conditional
            when:
              ref: "{{params.enabled}}"
              equals: true
            steps:
              - id: review
                prompt: Review the change
        """)
        )

        started = self.sut.flow_start(
            str(flow_file),
            params={"enabled": True},
        )
        completed = self.sut.flow_next({step.instance_id: {} for step in started.steps})

        self.assertEqual(len(started.steps), 1)
        self.assertEqual(completed.status, "done")
        events_path = self.runs_dir / started.run_id / "events.jsonl"
        events = [
            json.loads(line) for line in events_path.read_text().strip().splitlines()
        ]
        event_types = [event["event"] for event in events]
        self.assertEqual(event_types.count("workflow_condition_evaluated"), 1)
        self.assertEqual(event_types.count("step_completed"), 1)
        self.assertEqual(event_types.count("turn_counted"), 1)
        self.assertEqual(event_types.count("run_completed"), 1)


class StubSessionReader:
    def __init__(self, session_id: str) -> None:
        self._session_id = session_id

    def read_session_id(self) -> str:
        return self._session_id


class TestFlowHarnessSessionIsolation(FlowHarnessTestBuild):
    """Two sessions sharing the same runs directory must not clobber each other's active run."""

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp()
        self.runs_dir = Path(self._tmpdir) / "runs"
        self.runs_dir.mkdir(parents=True)

        self._flow_file = Path(self._tmpdir) / "linear_3_step.yaml"
        self._flow_file.write_text(_LINEAR_FLOW_YAML)

        self.session_a = self._build(
            self._tmpdir, session_reader=StubSessionReader("session-a")
        )
        self.session_b = self._build(
            self._tmpdir, session_reader=StubSessionReader("session-b")
        )

    def test_both_sessions_can_start_a_run_concurrently_without_colliding(self):
        result_a = self.session_a.flow_start(str(self._flow_file))
        result_b = self.session_b.flow_start(str(self._flow_file))

        self.assertTrue((self.runs_dir / "active-session-a.json").exists())
        self.assertTrue((self.runs_dir / "active-session-b.json").exists())
        self.assertFalse((self.runs_dir / "active.json").exists())
        self.assertNotEqual(result_a.run_id, result_b.run_id)

    def test_each_session_only_advances_its_own_run(self):
        result_a = self.session_a.flow_start(str(self._flow_file))
        self.session_b.flow_start(str(self._flow_file))

        status_a = self.session_a.flow_status()
        status_b = self.session_b.flow_status()

        self.assertEqual(status_a.run_id, result_a.run_id)
        self.assertNotEqual(status_a.run_id, status_b.run_id)


class TestFlowHarnessScriptStepsAndIncludes(FlowHarnessTestBuild):
    def setUp(self):
        self._tmpdir = tempfile.mkdtemp()
        self.runs_dir = Path(self._tmpdir) / "runs"
        self.runs_dir.mkdir(parents=True)

    def _write(self, name: str, content: str) -> Path:
        path = Path(self._tmpdir) / name
        path.write_text(textwrap.dedent(content))
        return path

    def _build_with_allowlist(self) -> FlowRunOrchestrator:
        return self._build(
            self._tmpdir,
            command_allowlist_resolver=StubCommandAllowlistResolver(
                [
                    sys.executable,
                    "bash",
                ]
            ),
        )

    def _drive_to_done(self, sut, first_result, max_iterations: int = 5):
        result = first_result
        for _ in range(max_iterations):
            if result.status != "ready" or not result.steps:
                return result
            outputs = {
                step.instance_id: {}
                for step in result.steps
                if step.step_id in ("from_file", "sub.leaf")
            }
            if not outputs:
                return result
            result = sut.flow_next(outputs)
        return result

    def test_flow_combining_prompt_file_script_step_and_aliased_include_reaches_done(
        self,
    ):
        self._write("prompt.md", "Please review the change")
        succeed_script = Path(self._tmpdir) / "succeed.py"
        succeed_script.write_text("print('{\"ok\": true}')\n")
        self._write(
            "sub.yaml",
            """
            steps:
              - id: leaf
                prompt: Do the leaf step
        """,
        )
        flow_file = self._write(
            "combined.yaml",
            f"""
            name: combined
            max_turns: 10
            steps:
              - id: from_file
                prompt_file: prompt.md
              - id: gate
                type: script
                command: ["{sys.executable}", "{succeed_script}"]
                depends_on: [from_file]
              - include: sub.yaml
                as: sub
        """,
        )

        sut = self._build_with_allowlist()
        start_result = sut.flow_start(str(flow_file))

        first_result = sut.flow_next(
            {s.instance_id: {} for s in start_result.steps if s.step_id == "from_file"}
        )
        result = self._drive_to_done(sut, first_result)

        self.assertEqual(result.status, "done", result.error)

    def test_script_step_exhausting_max_attempts_on_flow_start_fails_the_run(self):
        fail_script = Path(self._tmpdir) / "fail.py"
        fail_script.write_text("import sys\nsys.exit(1)\n")
        flow_file = self._write(
            "failing.yaml",
            f"""
            name: failing
            max_turns: 10
            steps:
              - id: gate
                type: script
                command: ["{sys.executable}", "{fail_script}"]
                max_attempts: 2
        """,
        )

        sut = self._build_with_allowlist()
        start_result = sut.flow_start(str(flow_file))

        self.assertEqual(start_result.steps, [])
        self.assertEqual(start_result.status, "failed")
        self.assertIn("gate", start_result.error)
        self.assertIn("exhausted all 2 attempt(s)", start_result.error)
        self.assertIn("exited with code 1", start_result.error)
        self.assertIn("Stop here", start_result.error)

    def test_packaged_script_file_resolves_executes_and_persists_absolute_path(self):
        package = Path(self._tmpdir) / "review"
        scripts = package / "scripts"
        scripts.mkdir(parents=True)
        script = scripts / "validate.py"
        script.write_text(
            "import json\n"
            "import sys\n"
            "print(json.dumps({'strict': '--strict' in sys.argv}))\n"
        )
        flow_file = package / "workflow.yaml"
        flow_file.write_text(
            textwrap.dedent(f"""
            id: review
            name: review
            max_turns: 10
            steps:
              - id: validate
                type: script
                file: validate.py
                executor: "{sys.executable}"
                args: [--strict]
        """)
        )

        sut = self._build_with_allowlist()
        result = sut.flow_start(str(flow_file))

        self.assertEqual(result.status, "done", result.error)
        snapshot = (self.runs_dir / result.run_id / "workflow.yaml").read_text()
        self.assertIn(str(script.resolve()), snapshot)
        self.assertNotIn("file: validate.py", snapshot)

    def test_inline_command_executes_as_one_shell_command(self):
        flow_file = self._write(
            "command.yaml",
            """
            name: command
            max_turns: 10
            steps:
              - id: status
                type: command
                command: |
                  printf '{"ok": true}'
        """,
        )

        sut = self._build_with_allowlist()
        result = sut.flow_start(str(flow_file))

        self.assertEqual(result.status, "done", result.error)

    def test_agent_step_reopened_by_a_failing_downstream_script_eventually_exhausts_and_fails_the_run(
        self,
    ):
        # A script step's failure is attributed back to its nearest completed agent-type
        # dependency (ScriptFailureAttributor) — the agent gets reopened to retry, on the theory
        # that a validation-style script failing right after an agent step is feedback on that
        # step's output. So it's step_one's own max_attempts that exhausts here, not doomed's.
        fail_script = Path(self._tmpdir) / "fail.py"
        fail_script.write_text("import sys\nsys.exit(1)\n")
        flow_file = self._write(
            "fails_on_second_step.yaml",
            f"""
            name: fails_on_second_step
            max_turns: 10
            steps:
              - id: step_one
                prompt: Say hello
                max_attempts: 2
              - id: doomed
                type: script
                command: ["{sys.executable}", "{fail_script}"]
                depends_on: [step_one]
        """,
        )

        sut = self._build_with_allowlist()
        start_result = sut.flow_start(str(flow_file))
        self.assertEqual([s.step_id for s in start_result.steps], ["step_one"])

        first = sut.flow_next({s.instance_id: {} for s in start_result.steps})
        self.assertEqual(first.status, "ready")
        self.assertEqual(first.steps[0].step_id, "step_one")
        self.assertIn("doomed", first.steps[0].rejection_reason)

        result = sut.flow_next({s.instance_id: {} for s in first.steps})

        self.assertEqual(result.status, "failed")
        self.assertIn("step_one", result.error)
        self.assertIn("exhausted all 2 attempt(s)", result.error)
        self.assertIn("doomed", result.error)
        self.assertIn("exited with code 1", result.error)
        self.assertIn("Stop here", result.error)


class TestFlowHarnessPackageResources(FlowHarnessTestBuild):
    def setUp(self):
        self._tmpdir = tempfile.mkdtemp()
        self.runs_dir = Path(self._tmpdir) / "runs"
        self.runs_dir.mkdir(parents=True)
        self.package = Path(self._tmpdir) / "review"
        for directory in ("steps", "prompts", "schemas", "subflows"):
            (self.package / directory).mkdir(parents=True, exist_ok=True)

    def test_bare_package_resources_resolve_from_their_conventional_directories(self):
        (self.package / "prompts" / "review.md").write_text(
            "Review the supplied change"
        )
        (self.package / "schemas" / "findings.json").write_text(
            json.dumps({"type": "array"})
        )
        (self.package / "steps" / "reviewer.yaml").write_text(
            textwrap.dedent("""
            id: review
            prompt_file: review.md
            outputs:
              - name: findings
                type: data
                schema_file: findings.json
        """)
        )
        (self.package / "subflows" / "child.yaml").write_text(
            textwrap.dedent("""
            steps:
              - id: leaf
                prompt: Review the child change
        """)
        )
        workflow = self.package / "workflow.yaml"
        workflow.write_text(
            textwrap.dedent("""
            id: package-review
            name: Package Review
            max_turns: 10
            steps:
              - uses: reviewer.yaml
              - include: child.yaml
                as: child
        """)
        )

        result = self._build(self._tmpdir).flow_start(str(workflow))

        prompts = {step.step_id: step.prompt for step in result.steps}
        self.assertTrue(prompts["review"].startswith("Review the supplied change"))
        self.assertIn('{"type": "array"}', prompts["review"])
        self.assertEqual(prompts["child.leaf"], "Review the child change")
        snapshot = (self.runs_dir / result.run_id / "workflow.yaml").read_text()
        self.assertIn("type: array", snapshot)
        self.assertNotIn("uses: reviewer.yaml", snapshot)
        self.assertNotIn("findings.json", snapshot)
        self.assertNotIn("include: child.yaml", snapshot)
        self.assertIn(
            str((self.package / "steps" / "reviewer.yaml").resolve()), snapshot
        )
        self.assertIn(
            str((self.package / "subflows" / "child.yaml").resolve()), snapshot
        )


if __name__ == "__main__":
    unittest.main()
