"""
solid-name: test_include_resolver
solid-category: unit-test
solid-spec: [SPEC-027]
solid-description: Tests inlining included sub-flow steps under an alias, qualifying IDs, rewriting intra-group sibling references, and detecting circular includes.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.delegation.worker_mode import WorkerMode
from harness.expression.inline_group_source_resolver import InlineGroupSourceResolver
from harness.flow.flow_validation_error import FlowValidationError
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.identity.local_nested_identity_qualifier import (
    LocalNestedIdentityQualifier,
)
from harness.include.dataclass_include_alias_group_replacer import (
    DataclassIncludeAliasGroupReplacer,
)
from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.include_cycle_guard import IncludeCycleGuard
from harness.include.include_group_dynamic_checker import IncludeGroupDynamicChecker
from harness.include.include_resolution_merger import IncludeResolutionMerger
from harness.include.include_resolver import IncludeResolver
from harness.include.include_source_expansion_preparer import (
    IncludeSourceExpansionPreparer,
)
from harness.include.include_source_resolver import IncludeSourceResolver
from harness.include.include_step_appender import IncludeStepAppender
from harness.include.include_traverser import IncludeTraverser
from harness.include.nested_include_alias_group_qualifier import (
    NestedIncludeAliasGroupQualifier,
)
from harness.include.nested_include_child_group_policy_selector import (
    NestedIncludeChildGroupPolicySelector,
)
from harness.include.nested_include_child_group_transformer import (
    NestedIncludeChildGroupTransformer,
)
from harness.include.nested_include_qualifier import NestedIncludeQualifier
from harness.include.nested_include_resolution_merger import (
    NestedIncludeResolutionMerger,
)
from harness.include.path_include_entry_reader import PathIncludeEntryReader
from harness.include.path_include_source_resolver import PathIncludeSourceResolver
from harness.include.workflow_include_policy_resolver import (
    WorkflowIncludePolicyResolver,
)
from harness.include.workflow_include_runtime_parser import WorkflowIncludeRuntimeParser
from harness.iteration.for_each_reference_parser import ForEachReferenceParser
from harness.path.path_builder import PathBuilder
from harness.path.path_canonicalizer import PathCanonicalizer
from harness.rule.combined_rule_presentation_factory import (
    CombinedRulePresentationFactory,
)
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.serialization.structured_mode_resolver import StructuredModeResolver
from harness.step.step_declaring_file_resolver import StepDeclaringFileResolver
from harness.step.step_output_reference_parser import StepOutputReferenceParser
from harness.step.step_qualifier import StepQualifier
from harness.step.step_source_annotator import StepSourceAnnotator
from harness.validation.ordered_string_collector import OrderedStringCollector
from harness.workflow.workflow_config_resource_loader import (
    WorkflowConfigResourceLoader,
)
from harness.workflow.workflow_execution_declaration import WorkflowExecutionDeclaration
from harness.workflow.workflow_expression_parser import WorkflowExpressionParser
from harness.workflow.workflow_package_root_locator import WorkflowPackageRootLocator
from harness.workflow.workflow_presentation_declaration import (
    WorkflowPresentationDeclaration,
)
from harness.workflow.workflow_resource_directory import WorkflowResourceDirectory
from harness.workflow.workflow_resource_path_classifier import (
    WorkflowResourcePathClassifier,
)
from harness.workflow.workflow_resource_path_resolver import (
    WorkflowResourcePathResolver,
)
from harness.workflow.workflow_resource_reference_factory import (
    WorkflowResourceReferenceFactory,
)


class UnusedConditionParser:
    def parse(self, raw):
        raise AssertionError("Static include tests do not declare conditions")


class EmptyWorkflowOutputParser:
    def parse(self, raw_outputs, declaring_file):
        return []


class StubFileLoader:
    def __init__(self, files: dict[str, dict]) -> None:
        self._files = files

    def load(self, path: Path):
        return self._files.get(str(path))


def _make_resolver(loader: StubFileLoader) -> IncludeResolver:
    error_factory = FlowValidationErrorFactory()
    source_annotator = StepSourceAnnotator()
    resource_path_resolver = WorkflowResourcePathResolver(
        WorkflowPackageRootLocator(),
        error_factory,
    )
    resource_loader = WorkflowConfigResourceLoader(loader, resource_path_resolver)
    reference_factory = WorkflowResourceReferenceFactory(
        WorkflowResourcePathClassifier(),
        WorkflowResourceDirectory.SUBFLOWS,
    )
    runtime_parser = WorkflowIncludeRuntimeParser(
        condition_parser=UnusedConditionParser(),
        for_each_parser=ForEachReferenceParser(
            expression_parser=WorkflowExpressionParser(),
            reference_parser=StepOutputReferenceParser(),
        ),
        expression_parser=WorkflowExpressionParser(),
        execution_resolver=StructuredModeResolver(
            decoder=PydanticModelDecoder(
                model_type=WorkflowExecutionDeclaration,
            ),
            field="execution",
            description="workflow include execution",
        ),
        presentation_resolver=StructuredModeResolver(
            decoder=PydanticModelDecoder(
                model_type=WorkflowPresentationDeclaration,
            ),
            field="presentation",
            description="workflow include presentation",
        ),
        error_factory=error_factory,
    )
    source_resolver = IncludeSourceResolver(
        resolvers=[
            PathIncludeSourceResolver(
                entry_reader=PathIncludeEntryReader(error_factory),
                declaring_file_resolver=StepDeclaringFileResolver(PathBuilder()),
                resource_loader=resource_loader,
                reference_factory=reference_factory,
                source_annotator=source_annotator,
                runtime_parser=runtime_parser,
                output_parser=EmptyWorkflowOutputParser(),
                error_factory=error_factory,
            ),
            InlineGroupSourceResolver(
                source_annotator,
                runtime_parser,
                error_factory,
            ),
        ],
        error_factory=error_factory,
    )
    resolution_merger = IncludeResolutionMerger(
        step_appender=IncludeStepAppender(),
        nested_merger=NestedIncludeResolutionMerger(
            ordered_strings=OrderedStringCollector(),
            dynamic_group_checker=IncludeGroupDynamicChecker(),
            child_group_transformer=NestedIncludeChildGroupTransformer(
                policy_selector=NestedIncludeChildGroupPolicySelector(),
                presentation_factory=CombinedRulePresentationFactory(),
                group_replacer=DataclassIncludeAliasGroupReplacer(),
            ),
        ),
    )
    return IncludeResolver(
        path_canonicalizer=PathCanonicalizer(PathBuilder()),
        traverser=IncludeTraverser(
            source_resolver=source_resolver,
            expansion_preparer=IncludeSourceExpansionPreparer(
                IncludeCycleGuard(error_factory),
                WorkflowIncludePolicyResolver(lambda: WorkerMode.SESSION),
            ),
            nested_qualifier=NestedIncludeQualifier(
                step_qualifier=StepQualifier(
                    metric_source_qualifier=Mock(), condition_qualifier=Mock()
                ),
                group_qualifier=NestedIncludeAliasGroupQualifier(
                    identity=LocalNestedIdentityQualifier()
                ),
            ),
            resolution_merger=resolution_merger,
        ),
    )


class TestIncludeResolver(unittest.TestCase):
    def test_qualifies_included_step_ids_with_alias(self):
        sub_flow_path = str(Path("/flows/sub.yaml"))
        loader = StubFileLoader(
            {sub_flow_path: {"steps": [{"id": "step_a", "prompt": "p"}]}}
        )
        sut = _make_resolver(loader)

        result = sut.resolve(
            [{"include": "sub.yaml", "as": "foo"}], "/flows/parent.yaml"
        )

        self.assertEqual([s["id"] for s in result.steps], ["foo.step_a"])
        self.assertEqual(
            result.alias_groups,
            [IncludeAliasGroup(alias="foo", member_ids=["foo.step_a"])],
        )

    def test_includes_same_sub_flow_twice_under_distinct_aliases_without_collision(
        self,
    ):
        sub_flow_path = str(Path("/flows/sub.yaml"))
        loader = StubFileLoader(
            {sub_flow_path: {"steps": [{"id": "step_a", "prompt": "p"}]}}
        )
        sut = _make_resolver(loader)

        result = sut.resolve(
            [
                {"include": "sub.yaml", "as": "foo"},
                {"include": "sub.yaml", "as": "bar"},
            ],
            "/flows/parent.yaml",
        )

        self.assertEqual(
            sorted(s["id"] for s in result.steps), ["bar.step_a", "foo.step_a"]
        )
        self.assertEqual(
            result.alias_groups,
            [
                IncludeAliasGroup(alias="foo", member_ids=["foo.step_a"]),
                IncludeAliasGroup(alias="bar", member_ids=["bar.step_a"]),
            ],
        )

    def test_rewrites_unqualified_sibling_dependency_within_group(self):
        sub_flow_path = str(Path("/flows/sub.yaml"))
        loader = StubFileLoader(
            {
                sub_flow_path: {
                    "steps": [
                        {"id": "step_a", "prompt": "p"},
                        {"id": "step_b", "prompt": "p", "depends_on": ["step_a"]},
                    ]
                }
            }
        )
        sut = _make_resolver(loader)

        result = sut.resolve(
            [{"include": "sub.yaml", "as": "foo"}], "/flows/parent.yaml"
        )

        step_b = next(s for s in result.steps if s["id"] == "foo.step_b")
        self.assertEqual(step_b["depends_on"], ["foo.step_a"])

    def test_leaves_top_level_step_depends_on_untouched(self):
        steps = [{"id": "top", "prompt": "p", "depends_on": ["other_top"]}]
        sut = _make_resolver(StubFileLoader({}))

        result = sut.resolve(steps, "/flows/parent.yaml")

        self.assertEqual(result.steps, steps)

    def test_raises_on_unresolvable_include(self):
        sut = _make_resolver(StubFileLoader({}))

        with self.assertRaises(FlowValidationError):
            sut.resolve(
                [{"include": "missing.yaml", "as": "foo"}], "/flows/parent.yaml"
            )

    def test_supports_transitive_includes(self):
        inner_path = str(Path("/flows/inner.yaml"))
        outer_path = str(Path("/flows/outer.yaml"))
        loader = StubFileLoader(
            {
                outer_path: {"steps": [{"include": "inner.yaml", "as": "inner"}]},
                inner_path: {"steps": [{"id": "leaf", "prompt": "p"}]},
            }
        )
        sut = _make_resolver(loader)

        result = sut.resolve(
            [{"include": "outer.yaml", "as": "outer"}], "/flows/parent.yaml"
        )

        self.assertEqual([s["id"] for s in result.steps], ["outer.inner.leaf"])

    def test_qualifies_dependency_on_nested_group_alias(self):
        inner_path = str(Path("/flows/inner.yaml"))
        outer_path = str(Path("/flows/outer.yaml"))
        loader = StubFileLoader(
            {
                inner_path: {"steps": [{"id": "process_step", "prompt": "p"}]},
                outer_path: {
                    "steps": [
                        {"include": "inner.yaml", "as": "process"},
                        {"id": "verify", "prompt": "p", "depends_on": ["process"]},
                    ]
                },
            }
        )
        sut = _make_resolver(loader)

        result = sut.resolve(
            [{"include": "outer.yaml", "as": "first"}],
            "/flows/parent.yaml",
        )

        verify = next(step for step in result.steps if step["id"] == "first.verify")
        self.assertEqual(verify["depends_on"], ["first.process"])
        nested_group = next(
            group for group in result.alias_groups if group.alias == "first.process"
        )
        self.assertEqual(nested_group.member_ids, ["first.process.process_step"])

    def test_raises_on_self_including_flow(self):
        cyclic_path = str(Path("/flows/cyclic.yaml"))
        loader = StubFileLoader(
            {
                cyclic_path: {"steps": [{"include": "cyclic.yaml", "as": "again"}]},
            }
        )
        sut = _make_resolver(loader)

        with self.assertRaises(FlowValidationError):
            sut.resolve(
                [{"include": "cyclic.yaml", "as": "first"}], "/flows/parent.yaml"
            )

    def test_qualifies_inline_group_step_ids_with_two_steps(self):
        sut = _make_resolver(StubFileLoader({}))

        result = sut.resolve(
            [
                {
                    "group": "review",
                    "steps": [
                        {"id": "draft", "prompt": "p"},
                        {"id": "approve", "prompt": "p", "depends_on": ["draft"]},
                    ],
                }
            ],
            "/flows/parent.yaml",
        )

        self.assertEqual(
            sorted(s["id"] for s in result.steps), ["review.approve", "review.draft"]
        )
        self.assertEqual(
            result.alias_groups,
            [
                IncludeAliasGroup(
                    alias="review",
                    member_ids=["review.draft", "review.approve"],
                )
            ],
        )

    def test_rewrites_unqualified_sibling_dependency_within_inline_group(self):
        sut = _make_resolver(StubFileLoader({}))

        result = sut.resolve(
            [
                {
                    "group": "review",
                    "steps": [
                        {"id": "draft", "prompt": "p"},
                        {"id": "approve", "prompt": "p", "depends_on": ["draft"]},
                    ],
                }
            ],
            "/flows/parent.yaml",
        )

        approve = next(s for s in result.steps if s["id"] == "review.approve")
        self.assertEqual(approve["depends_on"], ["review.draft"])

    def test_inline_group_leaves_external_dependency_untouched(self):
        sut = _make_resolver(StubFileLoader({}))

        result = sut.resolve(
            [
                {
                    "group": "review",
                    "steps": [
                        {"id": "draft", "prompt": "p", "depends_on": ["outside_step"]},
                    ],
                }
            ],
            "/flows/parent.yaml",
        )

        draft = next(s for s in result.steps if s["id"] == "review.draft")
        self.assertEqual(draft["depends_on"], ["outside_step"])

    def test_raises_on_empty_inline_group_steps(self):
        sut = _make_resolver(StubFileLoader({}))

        with self.assertRaises(FlowValidationError):
            sut.resolve([{"group": "review", "steps": []}], "/flows/parent.yaml")

    def test_inline_group_and_file_include_can_coexist(self):
        sub_flow_path = str(Path("/flows/sub.yaml"))
        loader = StubFileLoader(
            {sub_flow_path: {"steps": [{"id": "step_a", "prompt": "p"}]}}
        )
        sut = _make_resolver(loader)

        result = sut.resolve(
            [
                {"include": "sub.yaml", "as": "foo"},
                {"group": "bar", "steps": [{"id": "step_b", "prompt": "p"}]},
            ],
            "/flows/parent.yaml",
        )

        self.assertEqual(
            sorted(s["id"] for s in result.steps), ["bar.step_b", "foo.step_a"]
        )
        self.assertEqual(
            result.alias_groups,
            [
                IncludeAliasGroup(alias="foo", member_ids=["foo.step_a"]),
                IncludeAliasGroup(alias="bar", member_ids=["bar.step_b"]),
            ],
        )


if __name__ == "__main__":
    unittest.main()
