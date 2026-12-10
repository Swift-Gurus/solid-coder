import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mcp-server"))

from harness.workflow.workflow_context_values import WorkflowContextValues
from review.review_unit_source_identity_resolver_factory import (
    ReviewUnitSourceIdentityResolverFactory,
)

"""
solid-name: TestReviewUnitSourceIdentityResolverFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies the built review-unit source identity resolver claims no identity when no normalized review unit is supplied.
"""


class TestReviewUnitSourceIdentityResolverFactory(unittest.TestCase):
    def test_built_resolver_claims_no_identity_without_review_unit(self) -> None:
        resolver = ReviewUnitSourceIdentityResolverFactory().make()

        self.assertIsNone(resolver.resolve(WorkflowContextValues(entries=[])))


if __name__ == "__main__":
    unittest.main()
