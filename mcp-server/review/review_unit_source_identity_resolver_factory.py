"""Creates the resolver that attributes review units to their source identity."""

from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from review.normalized_review_unit import NormalizedReviewUnit
from review.review_unit_source_identity_resolver import (
    ReviewUnitSourceIdentityResolver,
    ReviewUnitSourceIdentityResolving,
)

"""
solid-name: ReviewUnitSourceIdentityResolverFactory
solid-category: factory
solid-spec: [SPEC-083]
solid-description: Builds the review-unit source identity resolver that decodes normalized review units into verified source and unit identities.
"""


class ReviewUnitSourceIdentityResolverFactory:
    def make(self) -> ReviewUnitSourceIdentityResolving:
        return ReviewUnitSourceIdentityResolver(
            PydanticModelDecoder(NormalizedReviewUnit)
        )
