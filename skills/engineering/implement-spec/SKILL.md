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

3. Create the integration branch. If the issue tracker closes work through PRs, or a PR was requested, pushing the branch and opening a draft PR marked as closing the spec and tickets after the first merge in step 5 (a branch with no commits ahead of main can't open one) is a decision checkpoint for those operations and that target, separate from local branch work. The agent's autonomy policy decides how this checkpoint is resolved: if it is already settled, carry on; otherwise keep the integration branch local and report the pending push and draft PR.

4. Use **implementer subagents** to implement each ticket, each in its own worktree on its own branch. Pass each implementer the ticket, a pointer to the request this run is carrying out (or its relevant constraints as text when they exist only in the conversation), and any context needed for its checkpoints. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not;
   - calls the Skill tool with `tdd` to build the ticket;
   - commits its work on its own branch (if the work stays uncommitted, for example when the agent's autonomy policy holds commits, keep the uncommitted changes in that worktree, do not merge it, and report the pending commit and unmerged ticket);
   - after committing, merges the integration branch tip into its own branch before reporting done

5. When an **implementer subagent** or a fixer from step 7 reports done after committing its work and merging the integration branch tip into its own branch as described in step 4, merge its work to the integration branch with a **merger subagent**.

6. After each merge, update the **frontier** and start an **implementer subagent** for each ticket whose last blocker just landed on the integration branch, even if the blocker is still open on the tracker.

7. Once all tickets have merged into the integration branch, review the candidate at the integration branch tip. Call the Skill tool with this collection's own `code-review` skill against the fixed integration baseline. Where it was installed as a plugin, use the plugin-qualified name this skill was loaded under (`<plugin>:code-review`). A harness built-in that shares the bare name is a different review and does not satisfy this step. Resolve findings with the fixer or fixers selected by the governing review policy. Pass each fixer a pointer to the request this run is carrying out (or its relevant constraints as text when they exist only in the conversation) and any context needed for its checkpoints. Apply step 4's base check (reset onto the integration branch if needed), commit, pending-work, and merge-before-reporting instructions to each fixer's work in its own worktree. For each correction, the fixer calls the Skill tool with "tdd" where possible, at pre-agreed seams, including quick refactoring after each RED and each GREEN. Every correction or refactor must land through step 5's merger before the next HEAD-based review. Keep review before push. After each completed clean code review, the owning implementation coordinator calls the Skill tool with "improve-codebase-architecture" in automatic mode, subject only to its verified completed-baseline exception. Edits from that run and corrections from its own review follow the same fixer and merger rules. The final candidate and assessment require independent review before completion; leaf reviewers do not initiate this follow-up.

8. Pushing the final reviewed commit, opening or marking a PR ready for review, and closing tickets on a hosted tracker are decision checkpoints for those operations and targets, separate from local commits and opening a draft PR. Resolving landed tickets on a local markdown tracker proceeds directly. The agent's autonomy policy decides how each checkpoint is resolved. If a checkpoint is already settled, carry on; hold only what it leaves open.
   - **When the run calls for a PR** (the issue tracker closes work through PRs, or a PR was requested): if no PR exists yet and the push-and-PR checkpoint is still open, leave hosted tickets open and report the integration branch, the pending push and PR, and the tickets waiting on them. When that checkpoint is settled by step 8, or when a draft PR already exists, push the independently reviewed final commit after all tickets and review fixes have landed once the final push checkpoint is settled, verify that the remote branch head is that commit, open the PR marked as closing the spec and tickets if none exists yet, and mark the PR ready for review once its ready-for-review checkpoint is settled; if any of those PR checkpoints stay open, leave hosted tickets open and report the integration branch, the pending push or PR action, and the tickets waiting on them.
   - **When no PR is called for:** no push is required; resolve only tickets whose work and review fixes have landed using the issue tracker's usual closing method (directly on a local markdown tracker, or once the hosted ticket-closure checkpoint is settled on a hosted tracker), and report the integration branch and any pending hosted closures.
   Report any unmerged ticket or review fix as pending.

9. Of the worktrees this run created for **implementer subagents** or step 7 fixers, remove only those with no uncommitted work and all their work merged into the integration branch. Keep and report every other worktree.
