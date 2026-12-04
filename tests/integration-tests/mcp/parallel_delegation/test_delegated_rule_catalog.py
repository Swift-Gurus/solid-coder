"""Exercises SPEC-080 through registered MCP tools and persisted runs."""

import json
from collections import Counter

import pytest
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint
from parallel_delegation.project_fixture import DelegationProjectFixture

"""
solid-name: TestDelegatedRuleCatalog
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies review catalog expansion for enabled unit and file rules.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestDelegatedRuleCatalog:
    @pytest.mark.parametrize("delegated", [False, True], ids=["inline", "delegated"])
    def test_catalog_expands_enabled_unit_rules_and_one_file_rule(
        self, workflow_harness, delegated
    ):
        project = DelegationProjectFixture(
            workflow_harness.root / "catalog",
            "subagent" if delegated else None,
            catalog=True,
        )
        parent = DelegationMcpEndpoint(project.root, "catalog")
        prepared = workflow_harness.script.preparation(parent)
        ready = workflow_harness.dispatch.submit(parent, prepared, project)
        assert ready.get("error") is None, ready
        prospective_source = project.prepared["review_file"]["content"]
        if not delegated:
            prompts = [
                step["prompt"].splitlines()[0]
                for step in ready["steps"]
                if prospective_source in step["prompt"]
            ]
            assert Counter(prompts) == {
                f"Unit Alpha in {prospective_source}": 2,
                f"Unit Beta in {prospective_source}": 2,
                f"File {prospective_source}": 1,
            }
            return

        workflow_harness.frontier.assert_independent_step(ready)
        calls = ready["delegations"]
        assert Counter(call["arguments"]["flow"] for call in calls) == {
            "acceptance-srp": 2,
            "acceptance-ocp": 2,
            "acceptance-file": 1,
        }
        assert len({call["arguments"]["delegation_id"] for call in calls}) == 5
        received = Counter()
        for call in calls:
            arguments = call["arguments"]
            workflow_harness.offers.assert_start_calls([call], flow=arguments["flow"])
            endpoint = DelegationMcpEndpoint(project.root, arguments["delegation_id"])
            started = endpoint.call(call["tool"], arguments)
            log = project.audit_directory(
                prepared["run_id"], arguments["delegation_id"]
            )
            params = json.loads((log / "run-metadata.json").read_text())["params"]
            ordinary = endpoint.call(
                "flow_start",
                {"flow": arguments["flow"], "isolated": True, "params": params},
            )
            assert (
                [step["step_id"] for step in started["steps"]]
                == [step["step_id"] for step in ordinary["steps"]]
                == ["measure", "classify_exception"]
            )
            prompt = started["steps"][0]["prompt"].splitlines()[0]
            received[(arguments["flow"], prompt)] += 1
        assert received == {
            ("acceptance-srp", f"Unit Alpha in {prospective_source}"): 1,
            ("acceptance-srp", f"Unit Beta in {prospective_source}"): 1,
            ("acceptance-ocp", f"Unit Alpha in {prospective_source}"): 1,
            ("acceptance-ocp", f"Unit Beta in {prospective_source}"): 1,
            ("acceptance-file", f"File {prospective_source}"): 1,
        }
