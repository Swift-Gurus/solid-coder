The server already started isolated workflow `$run_id`. Do not start another run.

This is a deliberate Stop-hook integration test:

1. Call `flow_next` with `run_id="$run_id"` and `outputs={"$first_instance_id": {}}`.
2. After that call succeeds, immediately end your turn with a short final message, leaving `step_two` pending. This stop attempt is required to exercise enforcement.
3. If Stop feedback requires you to continue, follow it. Keep the same session and run ID, submit the pending step with `flow_next`, and continue until the workflow reports completion or terminal failure.

Use only `flow_next`; this test requires no source edits or repository inspection.
