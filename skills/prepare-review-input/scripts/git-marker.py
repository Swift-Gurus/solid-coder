#!/usr/bin/env python3
"""Save the current git HEAD as a marker file inside a folder.

Usage: git-marker.py save <dir>

Writes `<dir>/git-marker.json` = {"commit": "<HEAD sha>"}. Outside a git
repository (or without a commit) nothing is written and the exit code is 0.
"""

import argparse
import json
import subprocess
from pathlib import Path

MARKER_FILE = "git-marker.json"


def current_head() -> str | None:
    result = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def save(directory: str) -> None:
    commit = current_head()
    if commit is None:
        return
    target = Path(directory)
    target.mkdir(parents=True, exist_ok=True)
    (target / MARKER_FILE).write_text(json.dumps({"commit": commit}) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Save a git HEAD marker.")
    sub = parser.add_subparsers(dest="command", required=True)
    save_parser = sub.add_parser("save", help="Write git-marker.json into <dir>")
    save_parser.add_argument("directory")
    args = parser.parse_args()
    save(args.directory)


if __name__ == "__main__":
    main()
