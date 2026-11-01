"""
solid-description: Manages execution of external commands with file-based input and result handling.
solid-category: service
solid-tags: [hook, llm]
"""

import sys
from pathlib import Path

_MCP_DIR = Path(__file__).resolve().parents[2]
_MODULE_DIR = Path(__file__).resolve().parent
for _d in (_MCP_DIR, _MODULE_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from codex_prompt_executing import CodexPromptExecuting

"""
solid-name: CodexRunner
solid-category: service
solid-description: Delegates prompt execution to a configured Codex execution service.
"""


class CodexRunner:
    """Facade: all stored properties are protocol-typed; run() is pure delegation."""

    def __init__(
        self,
        prompt_executor: CodexPromptExecuting,
    ) -> None:
        self._prompt_executor = prompt_executor

    def run(self, prompt: str, timeout: int) -> str | None:
        return self._prompt_executor.execute(prompt, timeout)
