"""Supplies unique opaque tokens."""

from typing import Protocol

"""
solid-name: TokenGenerating
solid-category: abstraction
solid-description: Contract that defines how a unique opaque token is produced.
"""


class TokenGenerating(Protocol):
    def next_token(self) -> str: ...
