## What it does

`implement-spec` takes a [spec](https://www.aihero.dev/ai-coding-dictionary/spec) and its [tickets](https://www.aihero.dev/ai-coding-dictionary/ticket) and lands them in one run. The orchestrating [agent](https://www.aihero.dev/ai-coding-dictionary/agent) hands each ticket to an implementer [subagent](https://www.aihero.dev/ai-coding-dictionary/subagent) working in its own git worktree, merges each finished branch into a single **integration branch**, runs this collection's own [code-review](https://aihero.dev/skills-code-review) over the result, and resolves the tickets. Where the collection was installed as a plugin, it calls that review by its plugin-qualified name, because a built-in can share the bare name `code-review`.

It reads the tickets as a **task graph**, not a list. Blocking edges decide what can start, so at any moment there is a **frontier** of tickets whose blockers have all landed, and every ticket on the frontier runs at once. That is the difference from working the tickets one by one. The graph's shape sets the pace, not the tickets' order on the tracker.

Once every ticket has merged, the integration branch tip contains the candidate for the HEAD-based review. Before re-review, each correction or refactor is committed on the fixer's own branch and lands through the merger. This includes automatic refactoring and corrections from its review. The completed refactor baseline names the independently reviewed final revision and assessment. Pushing, opening or readying a PR, and (when no PR is called for) closing landed tickets go ahead unless the agent's autonomy policy holds them; apart from the first push that opens the draft PR, nothing more is pushed until the work has passed independent review.

## When to reach for it

Type `/implement-spec`, or the agent can invoke it when the task fits. Pushing, opening or readying a PR, and (when no PR is called for) closing landed tickets proceed unless the agent's autonomy policy holds them; when held, the run stops at the integration branch and reports the pending operations and any tickets waiting on them.

| Your situation | Reach for |
| --- | --- |
| A spec, split into tickets with blocking edges, that you want landed in one run | `/implement-spec` |
| One ticket at a time, in your own [context window](https://www.aihero.dev/ai-coding-dictionary/context-window), [clearing](https://www.aihero.dev/ai-coding-dictionary/clearing) between tickets | [implement](https://aihero.dev/skills-implement) |
| A spec that isn't split into tickets yet | [to-tickets](https://aihero.dev/skills-to-tickets) first |
| A small piece of work with no real graph to it | [implement](https://aihero.dev/skills-implement) directly |

## Prerequisites

- **An issue tracker.** The skill reads the tickets from, and resolves them on, the tracker [setup-matt-pocock-skills](https://aihero.dev/skills-setup-matt-pocock-skills) configured. If none has been configured, running `setup-matt-pocock-skills` is a decision checkpoint under the agent's autonomy policy: if already settled, the agent runs setup; otherwise it holds tracker operations and reports the missing setup rather than guessing.
- **Tickets with blocking edges**, as [to-tickets](https://aihero.dev/skills-to-tickets) writes them. Without edges the graph is flat and every ticket starts at once.
- **A [harness](https://www.aihero.dev/ai-coding-dictionary/harness) that runs subagents in the background and gives each one a git worktree.** The skill exists to run tickets at the same time, so on a harness that runs subagents one at a time, it is only a slower `implement`.

## The integration branch

The integration branch holds the tickets and review fixes that have merged. The orchestrator passes each implementer and each fixer a pointer to the request this run is carrying out (or its relevant constraints as text when they exist only in the conversation) along with any context needed for its checkpoints. The run keeps and reports every worktree with uncommitted or unmerged work. Each implementer:

1. confirms its worktree is based on the integration branch before it starts and resets onto it if needed,
2. builds its ticket with [tdd](https://aihero.dev/skills-tdd), red-green one slice at a time,
3. after committing, merges the integration branch tip into its own branch before reporting done, so landing it is a fast-forward.

Each fixer follows steps 1 and 3.

Whether the configured tracker closes work through pull requests, or a pull request was requested, picks how the run finishes:

- **PR called for and allowed:** after the first merge, the skill pushes the integration branch and opens a draft PR marked as closing the spec and tickets. Apart from that first push, nothing more is pushed until all tickets and review fixes have landed and passed independent review. Then it pushes the final reviewed commit, verifies that the remote branch head is that commit, opens the PR marked as closing the spec and tickets if none exists yet, and marks it ready for review, leaving hosted tickets open for the PR to close when it merges (reporting any unmerged ticket or review fix as pending).
- **PR called for, but a step is held:** if the agent's autonomy policy holds pushing or PR creation after the first merge, the integration branch stays local and the run reports the pending push and draft PR. At the end, if no PR exists yet and the autonomy policy holds pushing or opening a PR, nothing is pushed, hosted tickets stay open, and the run reports the integration branch, the pending push and PR, the tickets waiting on them, and any unmerged work. Otherwise, only the held step (pushing, opening, or marking the PR ready) waits, hosted tickets stay open, and the run reports the integration branch, the pending push or PR action, the tickets waiting on them, and any unmerged work.
- **No PR called for:** no push is required. The run stops on the integration branch and resolves only tickets whose work and review fixes have landed (directly on a local markdown tracker, or on a hosted tracker unless the agent's autonomy policy holds hosted ticket closure, in which case hosted tickets stay open and pending closures are reported), reporting the integration branch and any unmerged work.

Implementers talk to the orchestrator through [context pointers](https://www.aihero.dev/ai-coding-dictionary/context-pointer) (the spec, the ticket, shared exploration notes, earlier commits) rather than pasted summaries. This keeps each subagent's prompt small and leaves room in the orchestrator's window for the graph.

## Common questions

**How is this different from running `/implement` on each ticket myself?**

This is the question the skill exists to answer. Before it shipped, people kept building their own versions, and one user described the need: they wanted "subagents implement the tickets" instead of having "to individually create new session and tell them to implement a ticket one by one, when a spec may contain over 5 tickets." With `implement` you are the dispatcher: one [session](https://www.aihero.dev/ai-coding-dictionary/session) per ticket, clearing in between, and keeping track yourself of which tickets are unblocked. `implement-spec` hands that job to one orchestrating session. The price is that you no longer read each ticket's work as it lands; you review the integration branch at the end. To start a run, clear the context and type `/implement-spec` with a pointer to the spec (an issue number or a file path). For a small change with no real graph, skip it and use `implement` directly.

**Does it need GitHub? I want it to stop at the branch.**

No, not any more. One user who liked the in-progress version had exactly this complaint: "it creates a PR at the end, which requires an online repository like GitHub. I wish it could do the same work offline and stop at the branch where all the work is merged." The run now ends on the integration branch. A PR opens only when the configured tracker closes work through PRs or you ask for one, so on a local markdown tracker the run resolves the tickets whose work has merged directly and reports any still pending. When a PR is called for, pushing and opening or readying the PR go ahead unless the agent's autonomy policy holds them (leaving hosted tickets open for the PR to close on merge); when no PR is called for, hosted ticket closure goes ahead unless held. Held operations are listed as pending.

**Its review and fix loop ran for hours, or kept "fixing" tickets that hadn't been built yet.**

A review of the whole spec before all its tickets land can mistake unbuilt work for a defect. Review the integrated result once its tickets are implemented, then resolve valid findings under the governing review policy. Corrections retain quick cleanup after each RED and each GREEN. Every completed clean code review sends the owning implementation coordinator to automatic [improve-codebase-architecture](https://aihero.dev/skills-improve-codebase-architecture): assess the assigned surface, implement eligible Strong recommendations, and independently review the final candidate together with its assessment. That skill's verified completed-baseline exception prevents repeating unchanged work. Leaf reviewers do not start this follow-up, and elapsed rounds do not establish completion.

**Does it drive tdd like implement does?**

It does now, though it didn't at first. Users running the in-progress version noticed that "the implementer subagents don't inherit the /tdd directive", so red-green stopped as soon as they scaled up from one ticket to a whole spec. Each implementer now builds its ticket with `tdd`. There is still no step where you agree seams interactively, as there is in an `implement` session, so name the seams in the spec or the tickets if you want them pinned.

**Two implementers running in parallel collided on the same file, or picked different names for the same thing.**

Worktrees don't remove collisions; they postpone them to merge time. A blocking edge written from ticket text is a guess about which files each ticket will touch, and two tickets on "different parts of the codebase" still share a message catalogue, a config registry, or a type. Each implementer sees only its own ticket and the shared notes, never the other's work in progress, so one user's web and mobile tickets added the same string as `blockedSince` and `blockedOn`. When two frontier tickets touch one shared file, either add a blocking edge between them so they run one after the other, or have the exploration notes fix the exact names each ticket adds.

**Blocked tickets never start, even after their blocker has merged.**

This is a known problem on GitHub. The tracker's blocked-by count only drops when a blocker *closes*, and tickets typically close when the PR merges, which is the end of the run. The tracker is the right source for the starting graph but a stale one mid-run. After each merge, the orchestrator starts any ticket whose last blocker landed on the integration branch, even if the tracker still shows the blocker as open.

**Does this replace Sandcastle or an AFK script?**

No. People ask because the skills now reach into implementation: "is Sandcastle still relevant? Your skills now seem to be able to handle implementation as well." `implement-spec` puts an agent in charge of orchestration inside one harness session, which needs no infrastructure and lets you watch and steer. For work that is truly [AFK](https://www.aihero.dev/ai-coding-dictionary/afk), a deterministic loop ([Sandcastle](https://github.com/mattpocock/sandcastle), a shell script, a CI job) is faster, cheaper, and more reliable, because no agent makes the orchestration decisions.

**A ticket's key test was skipped inside its worktree, and it reported green.**

A worktree holds only what git tracks. Tests that read gitignored fixtures, local databases, or credentials can silently skip there. For a ticket whose verification depends on untracked material, tell the orchestrator to run it in the main checkout instead.

## It's working if

- Several implementers are running at once whenever the graph allows, not one after another.
- A ticket starts as soon as its last blocker lands on the integration branch, not when the whole run ends.
- Every ticket's trace shows `tdd` running, with a failing test before the code.
- Merges into the integration branch are fast-forwards, not conflict resolutions.
- All merged work lands on one integration branch, and a PR exists only if the tracker closes work through PRs or one was requested.
- Landed tickets are resolved, except hosted tickets that stay open because an open PR covers them or because the agent's autonomy policy holds the push, PR, or hosted closure they wait on; when held, the run lists the pending operations and the tickets waiting on them.

## Where it fits

`implement-spec` is the build step of the main chain, as the parallel alternative to running [implement](https://aihero.dev/skills-implement) once per ticket:

```txt
grill-with-docs → to-spec → to-tickets → implement-spec → retro
```

Its neighbours are [to-tickets](https://aihero.dev/skills-to-tickets), which declares the blocking edges it reads as a task graph, and [code-review](https://aihero.dev/skills-code-review), which it runs over the integration branch before closing out. [ask-matt](https://aihero.dev/skills-ask-matt) is the router over the whole set when you are not sure which flow you are in.
