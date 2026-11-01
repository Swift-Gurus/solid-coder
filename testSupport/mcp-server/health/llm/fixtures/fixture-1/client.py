"""Offline CLI substitute reporting received launch settings."""

import json
import os
import sys
from pathlib import Path

result = json.dumps(
    {
        "arguments": sys.argv[1:],
        "budget": os.environ.get("MAX_MCP_OUTPUT_TOKENS"),
        "inherited": os.environ.get("REVIEW_FIXTURE_INHERITED"),
    }
)
if "--output-last-message" in sys.argv:
    destination = Path(sys.argv[sys.argv.index("--output-last-message") + 1])
    destination.write_text(result, encoding="utf-8")
    print(json.dumps({"type": "thread.started", "thread_id": "offline-fixture"}))
else:
    print(json.dumps({"type": "result", "result": result}))
