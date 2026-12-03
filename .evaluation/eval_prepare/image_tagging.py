"""Supplies tags for container images."""

from typing import Protocol

"""
solid-name: ImageTagging
solid-category: abstraction
solid-description: Contract that defines how a fresh container image tag is produced.
"""


class ImageTagging(Protocol):
    def next_tag(self) -> str: ...
