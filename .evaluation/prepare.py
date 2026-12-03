"""Entry point: prepare.py <skill path> <copy dir>; prepares a skill's evaluation copy."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_prepare.prepare_cli import PrepareCli
from eval_prepare.prepare_cli_factory import PrepareCliFactory

if __name__ == "__main__":
    cli: PrepareCli = PrepareCliFactory().make()
    sys.exit(cli.run(sys.argv[1:]))
