"""Finds the reason a flow engine session failed, if it did."""

from eval_prepare.reply_indexing import ReplyIndexing

"""
solid-name: SmokeTestReplyChecker
solid-category: utility
solid-description: Reports why a server did not answer every expected request successfully.
"""


class SmokeTestReplyChecker:
    def __init__(
        self, replies: ReplyIndexing, initialize_id: int, flow_start_id: int
    ) -> None:
        self._replies = replies
        self._initialize_id = initialize_id
        self._flow_start_id = flow_start_id

    def failure(self, output: str) -> str | None:
        indexed = self._replies.index(output)
        for request_id in (self._initialize_id, self._flow_start_id):
            if request_id not in indexed:
                return f"no reply to request {request_id}"
            if "error" in indexed[request_id]:
                return str(indexed[request_id]["error"])
        result = indexed[self._flow_start_id].get("result") or {}
        if result.get("isError"):
            return f"flow_start reported {result.get('content')}"
        return None
