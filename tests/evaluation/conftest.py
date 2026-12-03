"""Makes the evaluation preparation package and its test support importable."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for directory in (ROOT / ".evaluation", ROOT / "testSupport/evaluation/prepare"):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))
