"""Indexes newline-delimited JSON replies by id."""

from eval_prepare.json_decoding import JsonDecoding
from eval_prepare.reply_indexing import ReplyIndexing

"""
solid-name: JsonLineReplyIndex
solid-category: utility
solid-description: Groups line-delimited structured replies by the request id they answer.
"""


class JsonLineReplyIndex(ReplyIndexing):
    def __init__(self, decoder: JsonDecoding) -> None:
        self._decoder = decoder

    def index(self, output: str) -> dict[int, dict]:
        messages = (self._decoder.decode(line) for line in output.splitlines())
        return {
            message["id"]: message
            for message in messages
            if message and "id" in message
        }
