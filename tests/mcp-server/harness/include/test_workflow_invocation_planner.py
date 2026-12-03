"""Verifies that delegated include expansion preserves resolved invocations."""

import pytest
from harness.include.workflow_invocation_fixture import WorkflowInvocationFixture

"""
solid-name: TestWorkflowInvocationPlanner
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies delegated include identity, cardinality, dependency boundaries, and typed inputs.
"""


class TestWorkflowInvocationPlanner:
    @pytest.fixture(autouse=True)
    def stage_workflows(self, tmp_path):
        self.fixture = WorkflowInvocationFixture(tmp_path)

    def test_two_discovered_workflows_preserve_every_eligible_workflow_item_pair(self):
        result = self.fixture.resolve(
            [self.fixture.include(), self.fixture.include("second-worker")]
        )

        assert [
            (child.flow, child.item["identity"]) for child in result.invocations
        ] == [
            ("first-worker", "a"),
            ("first-worker", "b"),
            ("second-worker", "a"),
            ("second-worker", "b"),
        ]
        assert len({child.instance_id for child in result.invocations}) == 4
        assert [step.id for step in result.steps] == ["prepare"]

    def test_one_direct_noniterated_include_produces_one_invocation(self):
        result = self.fixture.resolve(
            [self.fixture.include(items=False, mode="subagent")], parallel=False
        )

        assert [child.flow for child in result.invocations] == ["first-worker"]

    def test_item_condition_keeps_only_matches_at_original_source_indexes(self):
        include = self.fixture.include()
        include["when"] = {"ref": "{{item.enabled}}", "equals": True}

        result = self.fixture.resolve([include], items=self.fixture.items)

        assert [
            (child.source_order, child.item["identity"]) for child in result.invocations
        ] == [
            (0, "a"),
            (2, "c"),
        ]

    def test_excluded_items_do_not_need_child_input_fields(self):
        include = self.fixture.include()
        include["when"] = {"ref": "{{item.enabled}}", "equals": True}
        include["with"] = {"facts": "{{item.facts}}"}
        selected = {"identity": "selected", "enabled": True, "facts": ["available"]}
        excluded = {"identity": "excluded", "enabled": False}

        result = self.fixture.resolve([include], items=[excluded, selected])

        assert [child.params for child in result.invocations] == [
            {"facts": ["available"]}
        ]

    def test_empty_expansion_releases_the_group_dependency(self):
        result = self.fixture.resolve(
            [self.fixture.include()], items=[], consumer="workers"
        )

        assert not result.invocations
        assert next(step for step in result.steps if step.id == "join").depends_on == []
        assert (
            next(
                group
                for group in result.groups
                if group.authored_alias == "first-worker"
            ).member_ids
            == []
        )

    def test_batch_labels_preserve_the_same_source_instance_ids(self):
        short = self.fixture.resolve([self.fixture.include()])
        batch = self.fixture.resolve([self.fixture.include(batch=True)])

        assert [child.instance_id for child in batch.invocations] == [
            child.instance_id for child in short.invocations
        ]
        assert len(batch.invocations) == 2

    def test_bindings_keep_the_item_object_parent_text_and_prepared_array(self):
        include = self.fixture.include()
        include["with"] = {
            "selection": "{{item}}",
            "content": "{{params.source}}",
            "facts": "{{steps.prepare.outputs.data}}",
        }

        result = self.fixture.resolve([include])

        assert result.invocations[0].params == {
            "selection": self.fixture.items[0],
            "content": self.fixture.params["source"],
            "facts": self.fixture.prepared,
        }

    def test_direct_selector_overrides_configured_sessions(self):
        result = self.fixture.resolve(
            [self.fixture.include(items=False, mode="subagent")],
            parallel=False,
            setting="session",
        )

        assert [child.worker_mode for child in result.invocations] == ["subagent"]

    @pytest.mark.parametrize(
        ("setting", "expected"),
        [(None, "session"), ("session", "session"), ("subagent", "subagent")],
    )
    def test_parallel_include_inherits_the_project_mode(self, setting, expected):
        result = self.fixture.resolve(
            [self.fixture.include(items=False)], setting=setting
        )

        assert [child.worker_mode for child in result.invocations] == [expected]
