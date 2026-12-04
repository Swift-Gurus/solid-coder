"""Generates tokens from random UUIDs."""

import uuid

from eval_prepare.token_generating import TokenGenerating

"""
solid-name: UuidTokenGenerator
solid-category: utility
solid-description: Produces collision-free random tokens for naming throwaway resources.
"""


class UuidTokenGenerator(TokenGenerating):
    def next_token(self) -> str:
        return uuid.uuid4().hex
