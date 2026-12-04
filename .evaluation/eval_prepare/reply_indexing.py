"""Indexes server replies by request id."""

from typing import Protocol

"""
solid-name: ReplyIndexing
solid-category: abstraction
solid-description: Contract for grouping the replies in a server output by the request they answer.
"""


class ReplyIndexing(Protocol):
    def index(self, output: str) -> dict[int, dict]: ...
