"""Resolves the batch labels for the declarations in one review file."""

from collections import Counter

from source.source_search_target import SourceSearchTarget

"""
solid-name: ReviewUnitBatchLabelResolver
solid-category: service
solid-spec: [SPEC-041, SPEC-079]
solid-description: Keeps unique declaration names as batch labels and distinguishes same-named declarations using their source unit identities.
"""


class ReviewUnitBatchLabelResolver:
    def resolve(self, targets: list[SourceSearchTarget]) -> list[str]:
        names = Counter(target.name for target in targets)
        return [
            target.name if names[target.name] == 1 else target.unit_identity
            for target in targets
        ]
