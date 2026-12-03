"""Decodes JSON objects with the standard library."""

import json

from eval_prepare.json_decoding import JsonDecoding

"""
solid-name: StandardJsonDecoder
solid-category: utility
solid-description: Turns a line of text into a structured object, ignoring lines that are not valid objects.
"""


class StandardJsonDecoder(JsonDecoding):
    def decode(self, line: str) -> dict | None:
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            return None
        return message if isinstance(message, dict) else None
