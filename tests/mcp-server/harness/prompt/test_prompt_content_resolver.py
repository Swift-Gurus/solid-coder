"""
solid-name: test_prompt_content_resolver
solid-category: unit-test
solid-spec: [SPEC-027]
solid-description: Tests resolving a step's prompt_file reference into inline prompt text relative to its flow file.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[4]) / "mcp-server"))

from harness.flow.flow_validation_error import FlowValidationError
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.path.path_builder import PathBuilder
from harness.path.prompt_file_path_resolver import PromptFilePathResolver
from harness.prompt.prompt_content_resolver import PromptContentResolver
from harness.prompt.prompt_file_loader import PromptFileLoader
from harness.prompt.resolved_prompt_applier import ResolvedPromptApplier
from harness.step.resolved_step_resources_applier import ResolvedStepResourcesApplier
from harness.step.resolved_step_resources_factory import ResolvedStepResourcesFactory
from harness.step.step_declaration import StepDeclaration
from harness.workflow.workflow_package_root_locator import WorkflowPackageRootLocator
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


class StubTextFileReader:
    def __init__(self, contents: dict[str, str]) -> None:
        self._contents = contents

    def read(self, path: Path):
        return self._contents.get(str(path))


def _make_resolver(reader: StubTextFileReader) -> PromptContentResolver:
    error_factory = FlowValidationErrorFactory()
    resource_path_resolver = WorkflowResourcePathResolver(
        WorkflowPackageRootLocator(),
        error_factory,
    )
    reference_factory = WorkflowResourceReferenceFactory(
        WorkflowResourcePathClassifier(),
        WorkflowResourceDirectory.PROMPTS,
    )
    return PromptContentResolver(
        path_resolver=PromptFilePathResolver(
            PathBuilder(),
            resource_path_resolver,
            reference_factory,
        ),
        prompt_loader=PromptFileLoader(reader, error_factory),
        prompt_applier=ResolvedPromptApplier(
            ResolvedStepResourcesFactory(),
            ResolvedStepResourcesApplier(),
        ),
    )


class TestPromptContentResolver(unittest.TestCase):
    def test_resolves_prompt_file_relative_to_flow_file(self):
        flow_path = "/flows/my_flow.yaml"
        prompt_path = str(Path("/flows/prompt.md"))
        reader = StubTextFileReader({prompt_path: "Do the thing"})
        sut = _make_resolver(reader)

        resolved = sut.resolve(
            StepDeclaration(id="step_a", prompt_file="prompt.md"),
            flow_path,
        )

        self.assertEqual(resolved.prompt, "Do the thing")

    def test_removes_prompt_file_key_once_resolved_so_the_step_survives_a_round_trip(
        self,
    ):
        flow_path = "/flows/my_flow.yaml"
        prompt_path = str(Path("/flows/prompt.md"))
        reader = StubTextFileReader({prompt_path: "Do the thing"})
        sut = _make_resolver(reader)

        resolved = sut.resolve(
            StepDeclaration(id="step_a", prompt_file="prompt.md"),
            flow_path,
        )

        self.assertIsNone(resolved.prompt_file)

    def test_leaves_inline_prompt_unchanged_when_no_prompt_file(self):
        sut = _make_resolver(StubTextFileReader({}))
        step = StepDeclaration(id="step_a", prompt="inline text")

        resolved = sut.resolve(step, "/flows/my_flow.yaml")

        self.assertEqual(resolved.prompt, "inline text")

    def test_raises_when_prompt_file_does_not_resolve(self):
        sut = _make_resolver(StubTextFileReader({}))

        with self.assertRaises(FlowValidationError) as ctx:
            sut.resolve(
                StepDeclaration(id="step_a", prompt_file="missing.md"),
                "/flows/my_flow.yaml",
            )

        self.assertIn("step_a", str(ctx.exception))
        self.assertIn("missing.md", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
