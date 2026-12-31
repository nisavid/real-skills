---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code. Use when implementing a spec as a dependency-aware graph of tickets."
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

The issue tracker should have been provided to you. If not, configuring it with `setup-matt-pocock-skills` is a decision checkpoint under the agent's autonomy policy. If it is already settled, call the Skill tool with "setup-matt-pocock-skills"; otherwise hold tracker operations and report the missing setup.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed.

Start every subagent with a fresh context window.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Steps

1. Read the spec and tickets to understand the task graph.

2. (optional) Use an **exploration subagent** to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch. If the issue tracker closes work through PRs, or a PR was requested, push the branch and open a draft PR marked as closing the spec and tickets after the first merge in step 5 (a branch with no commits ahead of main can't open one), unless the agent's autonomy policy holds pushing or PR creation (in which case keep the integration branch local and report the pending push and draft PR).

4. Use **implementer subagents** to implement each ticket, each in its own worktree on its own branch. Pass each implementer the ticket, a pointer to the request this run is carrying out (or its relevant constraints as text when they exist only in the conversation), and any context needed for its checkpoints. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not;
   - calls the Skill tool with `tdd` to build the ticket;
   - commits its work on its own branch (if the work stays uncommitted, for example when the agent's autonomy policy holds commits, keep the uncommitted changes in that worktree, do not merge it, and report the pending commit and unmerged ticket);
   - after committing, merges the integration branch tip into its own branch before reporting done

5. When an **implementer subagent** or a fixer from step 7 reports done after committing its work and merging the integration branch tip into its own branch as described in step 4, merge its work to the integration branch with a **merger subagent**.

6. After each merge, update the **frontier** and start an **implementer subagent** for each ticket whose last blocker just landed on the integration branch, even if the blocker is still open on the tracker.

7. Once all tickets have merged into the integration branch, review the candidate at the integration branch tip. Call the Skill tool with this collection's own `code-review` skill against the fixed integration baseline. Where it was installed as a plugin, use the plugin-qualified name this skill was loaded under (`<plugin>:code-review`). A harness built-in that shares the bare name is a different review and does not satisfy this step. Resolve findings with the fixer or fixers selected by the governing review policy. Pass each fixer a pointer to the request this run is carrying out (or its relevant constraints as text when they exist only in the conversation) and any context needed for its checkpoints. Apply step 4's base check (reset onto the integration branch if needed), commit, pending-work, and merge-before-reporting instructions to each fixer's work in its own worktree. For each correction, the fixer calls the Skill tool with "tdd" where possible, at pre-agreed seams, including quick refactoring after each RED and each GREEN. Every correction or refactor must land through step 5's merger before the next HEAD-based review. Apart from the first push that opens the draft PR in step 3, push nothing further until the work has passed independent review. After each completed clean code review, the owning implementation coordinator calls the Skill tool with "improve-codebase-architecture" in automatic mode, subject only to its verified completed-baseline exception. Edits from that run and corrections from its own review follow the same fixer and merger rules. The final candidate and assessment require independent review before completion; leaf reviewers do not initiate this follow-up.

8. Pushing the independently reviewed final commit, opening or marking a PR ready for review, and (when no PR is called for) closing landed tickets go ahead unless the agent's autonomy policy holds them. Apart from the first push that opens the draft PR in step 3, push nothing further until the work has passed independent review; resolving landed tickets on a local markdown tracker proceeds directly.
   - **When the run calls for a PR** (the issue tracker closes work through PRs, or a PR was requested): if no PR exists yet and the agent's autonomy policy holds pushing or opening a PR, leave hosted tickets open and report the integration branch, the pending push and PR, and the tickets waiting on them. Otherwise, after all tickets and review fixes have landed and passed independent review, push the final reviewed commit, verify that the remote branch head is that commit, open the PR marked as closing the spec and tickets if none exists yet, and mark it ready for review, leaving hosted tickets open for the PR to close when it merges; if the autonomy policy holds pushing, opening, or marking the PR ready, hold that step, leave hosted tickets open, and report the integration branch, the pending push or PR action, and the tickets waiting on them.
   - **When no PR is called for:** no push is required; resolve only tickets whose work and review fixes have landed using the issue tracker's usual closing method unless the autonomy policy holds hosted ticket closure (when held, leave hosted tickets open and report the integration branch and pending closures), and report the integration branch.
   Report any unmerged ticket or review fix as pending.

9. Of the worktrees this run created for **implementer subagents** or step 7 fixers, remove only those with no uncommitted work and all their work merged into the integration branch. Keep and report every other worktree.
