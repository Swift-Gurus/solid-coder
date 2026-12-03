"""Returns a fixed tag for ImageTagging."""

from eval_prepare.image_tagging import ImageTagging

"""
solid-name: FakeImageTagger
solid-category: unit-test
solid-description: Test double that supplies a predetermined container image tag.
"""


class FakeImageTagger(ImageTagging):
    def __init__(self, tag: str = "tag1") -> None:
        self._tag = tag

    def next_tag(self) -> str:
        return self._tag
