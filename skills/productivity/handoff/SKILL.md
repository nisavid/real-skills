---
name: handoff
description: "Compact the current conversation into a handoff document for another agent to pick up. Use when preparing a handoff so another agent can continue the work."
argument-hint: "What will the next session be used for?"
---

Saving the redacted handoff to its temporary path is a decision checkpoint (operation: file write; target: the proposed path under the OS temp directory; risk: writing session context outside the workspace, with secrets redacted). The agent's autonomy policy decides how this checkpoint is resolved. While it is unresolved, hold the write and return the redacted draft with its proposed path.

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save to the temporary directory of the user's OS (`$TMPDIR`, else `/tmp`; `%TEMP%` on Windows) - not the current workspace.

Include a "suggested skills" section in the document, naming which skills the next agent should call the Skill tool for.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.
