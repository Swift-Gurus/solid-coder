"""Asserts the applicability a rule workflow declares."""

import unittest

from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

"""
solid-name: RuleApplicabilityAssertions
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Asserts that a loaded rule workflow declares the scope, file extensions, unit kinds, and tags expected by its validation scenario.
"""


class RuleApplicabilityAssertions:
    def __init__(
        self, case: unittest.TestCase, scenario: RuleValidationScenario
    ) -> None:
        self._case = case
        self._scenario = scenario

    def assert_declared(self, workflow) -> None:
        self._case.assertIsNotNone(workflow.rule)
        self._case.assertEqual(workflow.rule.scope, self._scenario.rule_scope)
        self._case.assertEqual(
            workflow.rule.match.file_extensions.included,
            self._scenario.included_file_extensions,
        )
        self._case.assertEqual(
            workflow.rule.match.unit_kinds.included,
            self._scenario.included_unit_kinds,
        )
        self._case.assertEqual(
            workflow.rule.match.tags.included,
            self._scenario.included_tags,
        )
