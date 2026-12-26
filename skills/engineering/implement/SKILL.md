---
name: implement
description: "Implement a piece of work based on a spec or set of tickets. Use when implementing a scoped piece of work described by a spec or tickets."
---

Implement the work described by the user in the spec or tickets.

Fetching a referenced ticket or spec, editing code and tests in this checkout, running project checks, creating a local checkpoint commit on the current branch, and dispatching reviewers with their inputs are decision checkpoints (each naming the operation, target checkout, branch, or tracker item, and what could be changed or exposed). The agent's autonomy policy decides how each checkpoint is resolved. While one is unresolved, hold the dependent step and report what is waiting.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Call the Skill tool with "tdd" where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once the implementation is ready, creating a task-owned local checkpoint commit on the current branch through the governing Git workflow is a decision checkpoint, separate from the edit and check checkpoints above. Once it is resolved, create that commit. While it is unresolved, leave the work uncommitted, report the pending commit, and say that the work has not been reviewed, because `code-review` reads commits only. Needing a review does not resolve or bypass the commit checkpoint.

Once HEAD contains the work being judged, review it. Call the Skill tool with this collection's own `code-review` skill against the fixed point for this slice: the commit this run started from (the value of `git rev-parse HEAD` before your first change). Where it was installed as a plugin, use the plugin-qualified name this skill was loaded under (`<plugin>:code-review`). A harness built-in that shares the bare name is a different review and does not satisfy this step. For every subsequent correction or refactor, commit its task-owned changes under the same commit checkpoint before the next HEAD-based review; uncommitted changes cannot be credited as reviewed. Resolve findings under the governing review policy. After each completed clean code review, the owning implementation coordinator calls the Skill tool with "improve-codebase-architecture" in automatic mode, subject only to its verified completed-baseline exception. Return the final candidate and assessment for independent review before completion; leaf reviewers do not run this follow-up.

While the commit checkpoint is unresolved, finish by reporting the pending commit and unreviewed work. Once it is resolved, finish at the independently reviewed final checkpoint commit on the current branch. Any later change needs its own checkpoint commit and fresh affected review. Keep review before push; a local checkpoint commit does not resolve pushing or publication, which are separate decision checkpoints.
