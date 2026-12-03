"""Produces a unique image tag per call."""

from eval_prepare.image_tagging import ImageTagging
from eval_prepare.token_generating import TokenGenerating

"""
solid-name: UniqueImageTagger
solid-category: utility
solid-description: Produces collision-free throwaway tags for evaluation container images.
"""


class UniqueImageTagger(ImageTagging):
    def __init__(self, repository: str, tokens: TokenGenerating) -> None:
        self._repository = repository
        self._tokens = tokens

    def next_tag(self) -> str:
        return f"{self._repository}:{self._tokens.next_token()}"
