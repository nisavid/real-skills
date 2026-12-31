---
name: implement
description: "Implement a piece of work based on a spec or set of tickets. Use when implementing a scoped piece of work described by a spec or tickets."
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Call the Skill tool with "tdd" where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once the implementation is ready, commit your task-owned work to the current branch through the governing Git workflow. If the work stays uncommitted (for example, when the agent's autonomy policy holds commits), report the pending commit and say that the work has not been reviewed, because `code-review` reads commits only.

Once HEAD contains the work being judged, review it. Call the Skill tool with this collection's own `code-review` skill against the fixed point for this slice: the commit this run started from (the value of `git rev-parse HEAD` before your first change). Where it was installed as a plugin, use the plugin-qualified name this skill was loaded under (`<plugin>:code-review`). A harness built-in that shares the bare name is a different review and does not satisfy this step. For every subsequent correction or refactor, commit its task-owned changes before the next HEAD-based review; uncommitted changes cannot be credited as reviewed. Resolve findings under the governing review policy. After each completed clean code review, the owning implementation coordinator calls the Skill tool with "improve-codebase-architecture" in automatic mode, subject only to its verified completed-baseline exception. Return the final candidate and assessment for independent review before completion; leaf reviewers do not run this follow-up.

Finish at the independently reviewed final commit on the current branch, or report the pending commit and unreviewed work if commits are held. Any later change needs its own commit and fresh affected review. Pushing or publishing is a separate decision checkpoint beyond local commits: keep review before push, carry on if the agent's autonomy policy already settles publication, and hold only what it leaves open while reporting what is waiting.
