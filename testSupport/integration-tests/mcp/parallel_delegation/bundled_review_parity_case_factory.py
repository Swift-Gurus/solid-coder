"""Builds prepared-source bundled review parity scenarios."""

import json
from collections.abc import Callable
from functools import partial
from pathlib import Path

from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.bundled_review_advancement import BundledReviewAdvancement
from parallel_delegation.bundled_review_artifact_damage import (
    BundledReviewArtifactDamage,
)
from parallel_delegation.bundled_review_canned_submissions import (
    BundledReviewCannedSubmissions,
)
from parallel_delegation.bundled_review_output_formatter import (
    BundledReviewOutputFormatter,
)
from parallel_delegation.bundled_review_parity_case import BundledReviewParityCase
from parallel_delegation.bundled_review_results import BundledReviewResults
from parallel_delegation.linked_flow_process import LinkedFlowProcess

from testSupport.harness.workflow.bundled_review_rule_policy_writer import (
    BundledReviewRulePolicyWriter,
)
from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

"""
solid-name: BundledReviewParityCaseFactory
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Builds test scenarios for bundled review parity.
"""


class BundledReviewParityCaseFactory:
    def make(
        self,
        project: Path,
        repository: Path,
        read_events: Callable[[Path], list[dict]],
        *,
        empty: bool = False,
    ) -> BundledReviewParityCase:
        project.mkdir()
        GitWorkingTreeFixture(project).initialize()
        BundledReviewRulePolicyWriter(repository, project).write_only(
            ("frontmatter", "srp")
        )
        (project / ".solid-coder/config.toml").write_text(
            "[feature_flags]\nflow_plain_text_response = false\n"
            '[flow_engine]\nparallel_delegate = "subagent"\n'
        )
        runs = solid_coder_project_dir(project) / "runs" / "subagents"
        formatter = BundledReviewOutputFormatter(
            BundledReviewCannedSubmissions().for_step
        )
        return BundledReviewParityCase(
            parent=LinkedFlowProcess(project, "bundle-parity"),
            worker=partial(LinkedFlowProcess, project),
            target=project / "Prospective.swift",
            prospective=(
                "// An empty file has no review units.\n"
                if empty
                else "enum Twin { struct Nested { func prospectOnly() {} } }\n"
                "enum Twin { struct Nested { func prospectOnly() {} } }\n"
            ),
            advance=BundledReviewAdvancement(formatter.format).drive,
            result=BundledReviewResults(runs, read_events, json.loads).read,
            damage_artifact=BundledReviewArtifactDamage(runs).apply,
        )
