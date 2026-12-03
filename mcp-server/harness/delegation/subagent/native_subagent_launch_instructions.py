"""Shared host instructions for launching an issued workflow in a fresh subagent."""

NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS = (
    'Launch fresh native subagents. In Codex, explicitly pass fork_turns="none" to spawn_agent. '
    "Give each worker a self-contained prompt with the exact issued flow_start call and arguments. "
    "Workers call flow_next with the returned child run_id until terminal status."
)

NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS = (
    "Retain each delegation_id and its native host handle from launch until completion. "
    "Never launch a repeated ID, even before its worker claims the workflow. "
    "Once all available launches and ready work are handled, wait for a terminal worker notification. "
    "In Codex call wait_agent with timeout_ms=600000. Workers should only send their terminal message. "
    "Collect with flow_next without outputs after a terminal notification. If native wait is interrupted "
    "without terminal activity, one flow_next can stay pending for a durable outcome. "
    "Report a dispatch failure by its issued delegation_id through delegation_failures."
)
