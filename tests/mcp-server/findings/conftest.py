"""Makes submission regression support and existing runtime paths importable."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for directory in (
    ROOT / "testSupport/mcp-server/findings/submission",
    ROOT / "mcp-server/health",
    ROOT / "mcp-server/health/config",
    ROOT / "mcp-server/health/codex",
    ROOT / "mcp-server/health/llm",
):
    sys.path.insert(0, str(directory))
