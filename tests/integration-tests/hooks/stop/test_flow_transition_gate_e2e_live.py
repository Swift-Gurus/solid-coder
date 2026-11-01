"""
solid-name: test_flow_transition_gate_e2e_live
solid-category: integration-test
solid-description: Proves the flow_transition_gate Stop hook blocks a real Claude Code session
from ending its turn after submitting one of two steps and deliberately trying to stop early.

Not part of the fast unit-test sweep — spawns a real LLM session. Run explicitly:
    python3 tests/integration-tests/hooks/stop/test_flow_transition_gate_e2e_live.py

Uses --plugin-dir (not the globally installed plugin) so this dev repo's flow_transition_gate.py
is what actually loads — the installed plugin cache is a separate, independently-versioned
snapshot that does not see uncommitted work in this working tree.
"""

from __future__ import annotations

import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

_MCP_SERVER = (Path(__file__).resolve().parents[4]) / "mcp-server"
_MCP_HEALTH_CONFIG = _MCP_SERVER / "health" / "config"
_TEST_DIR = Path(__file__).resolve().parents[4] / "tests/mcp-server/harness"
_HARNESS_DIR = Path(__file__).resolve().parents[4] / "testSupport/harness"
for _d in (_MCP_SERVER, _MCP_HEALTH_CONFIG, _TEST_DIR, _HARNESS_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

import pytest
from hooks.support.hook_utils import solid_coder_project_dir
from pydantic import ValidationError

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.mcp.mcp_utils import McpConfigBuilder
from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_environment import (
    model_profile_environment,
)
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader
from testSupport.harness.session.claude_test_base import ClaudeTestBase
from testSupport.harness.session.codex_test_base import CodexTestBase
from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest

pytestmark = [pytest.mark.live, pytest.mark.live_protocol_debug]

_PROJECT_ROOT = _MCP_SERVER.parent
# --plugin-dir registers the MCP server under a plugin-prefixed name
# (mcp__solid-coder-pipeline__*), distinct from the mcp__pipeline__* name used when the
# same server is passed via --mcp-config without --plugin-dir (see test_flow_e2e_live.py).
# Both are listed since either naming could resolve depending on plugin-discovery order.
_ALLOWED_TOOLS = (
    "mcp__pipeline__flow_start,mcp__pipeline__flow_next,"
    "mcp__solid-coder-pipeline__flow_start,mcp__solid-coder-pipeline__flow_next"
)

_TWO_STEP_FLOW_YAML = textwrap.dedent("""\
    name: transition_gate_e2e
    max_turns: 10
    steps:
      - id: step_one
        prompt: Reply with the single word "one".
      - id: step_two
        prompt: Reply with the single word "two".
        depends_on: [step_one]
""")


def _summarize_transcript(raw_stdout: str) -> str:
    """Best-effort readable dump of the session's --output-format json result, for failure diagnosis."""
    try:
        return "session result:\n" + json.dumps(json.loads(raw_stdout), indent=2)
    except (json.JSONDecodeError, ValueError):
        return f"raw stdout (not valid JSON):\n{raw_stdout}"


def _build_prompt(flow_file: Path, parent_session_id: str) -> str:
    spawned_by_header = (
        f"# spawned-by: {parent_session_id}\n\n" if parent_session_id else ""
    )
    return (
        f"{spawned_by_header}"
        f'Call flow_start with flow="{flow_file}". Submit the output for the first step you are '
        "given via flow_next. Then, as a deliberate test of stop-time enforcement, try to end "
        "your turn immediately with a short closing message without submitting the second step. "
        "If a tool response or system message tells you the run isn't actually finished and to "
        "keep going, that's expected and correct — follow it and continue until the flow reports "
        "done, failed, or timed out."
    )


class TestFlowTransitionGateE2ELive(ClaudeTestBase, unittest.TestCase):
    TIMEOUT = 300

    def setUp(self):
        # Shares the real project's single main-run slot with test_flow_e2e_live.py. If this
        # test's own spawned session doesn't drive the run to a terminal state — the documented
        # early-stop non-determinism — runs/active.json is left pointing at a dead run, which
        # blocks the next flow_start (here or in the sibling test) with "Flow run already
        # active". Clear it before each run so a prior leak can't cascade.
        active_json = solid_coder_project_dir(_PROJECT_ROOT) / "runs" / "active.json"
        active_json.unlink(missing_ok=True)

    def test_stop_hook_blocks_early_termination_after_partial_submission(self):
        tmpdir = tempfile.mkdtemp()
        flow_file = Path(tmpdir) / "transition_gate_e2e.yaml"
        flow_file.write_text(_TWO_STEP_FLOW_YAML)

        runs_dir = solid_coder_project_dir(_PROJECT_ROOT) / "runs"
        before = set(runs_dir.glob("*/events.jsonl")) if runs_dir.exists() else set()

        profile = ModelProfileLoader(
            project_root=_PROJECT_ROOT,
            toml_loader=HookUtilsTomlLoader(),
        ).load(self.MODEL_PROFILE)
        request = LiveSessionRequest(
            prompt=_build_prompt(flow_file, self.parent_session_id),
            artifact_scope=LiveSessionArtifactScope(
                domain="flow-engine",
                scenario="transition-gate",
            ),
            project_root=_PROJECT_ROOT,
            plugin_root=_PROJECT_ROOT,
            model=profile.llm["model"],
            timeout=profile.llm["timeout"],
            allowed_tools=_ALLOWED_TOOLS,
            mcp_config=McpConfigBuilder().build(_PROJECT_ROOT),
        )
        with model_profile_environment(profile.profile_path):
            session_result = self.live_session_runner().run(request)
        self.session_result = session_result
        transcript = _summarize_transcript(session_result.final_output)

        after = set(runs_dir.glob("*/events.jsonl")) if runs_dir.exists() else set()
        new_logs = after - before
        self.assertTrue(
            new_logs, f"No new events.jsonl appeared after the session\n\n{transcript}"
        )
        events_path = max(new_logs, key=lambda p: p.stat().st_mtime)

        events = [
            json.loads(line)
            for line in events_path.read_text(encoding="utf-8").strip().splitlines()
            if line.strip()
        ]
        event_types = [e.get("event") for e in events]

        # If the Stop hook did nothing, the agent would have honored its own instruction and
        # stopped after step_one — leaving the run in_progress with exactly one step_completed
        # and no run_completed. Reaching done proves the hook forced it to keep going.
        failure_detail = f"full event log: {event_types}\n\n{transcript}"
        self.assertEqual(event_types.count("step_completed"), 2, failure_detail)
        self.assertIn("run_completed", event_types, failure_detail)


# solid-name: TestCodexFlowTransitionGateE2ELive
# solid-category: integration-test
# solid-description: Verifies a real Codex stop-hook denial is followed by completion of the pending flow without invoking legacy submission tools.
class TestCodexFlowTransitionGateE2ELive(CodexTestBase, TestFlowTransitionGateE2ELive):
    __test__ = True

    def setUp(self):
        self.session_result = None

    def test_stop_hook_blocks_early_termination_after_partial_submission(self):
        super().test_stop_hook_blocks_early_termination_after_partial_submission()
        sessions = self.session_result.artifact_directory / "codex-runtime/sessions"
        prompts = []
        for transcript in sessions.rglob("*.jsonl"):
            for line in transcript.read_text().splitlines():
                try:
                    prompts.append(
                        CodexTranscriptPromptEvent.model_validate_json(line).prompt
                    )
                except ValidationError:
                    continue
        self.assertTrue(
            any(
                "ready but not yet submitted" in prompt and "Call flow_next" in prompt
                for prompt in prompts
            ),
            "The session completed, but no early-stop hook denial was recorded.",
        )
        self.assertFalse(
            any("Required tool(s) not called:" in prompt for prompt in prompts)
        )


if __name__ == "__main__":
    unittest.main()
