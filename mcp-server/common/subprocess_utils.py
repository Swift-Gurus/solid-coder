"""
solid-description: Shared helper for executing shell commands and returning their success status and captured output.
solid-category: utility
solid-tags: [utility, service]
"""

from process.subprocess.subprocess_adapter import SubprocessAdapter

# SkillRunner still imports this public name. Keep its callable contract while
# using the canonical protocol-backed process boundary rather than a second body.
run_cmd = SubprocessAdapter().run
