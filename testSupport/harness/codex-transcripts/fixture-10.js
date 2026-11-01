const payload = {submissions: {testing: {files: [{file_path: "/tmp/ReviewTarget.swift"}]}}};
mutate(payload);
await tools.mcp__pipeline__submit_batch_findings(payload);
