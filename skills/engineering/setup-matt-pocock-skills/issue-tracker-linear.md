## Linear sync

The GitHub issues here sync to Linear team `<team name and key>`, and people read their status in Linear. Keep working with issue text, labels and comments on GitHub, as above. The sync carries whether an issue is open or closed. It doesn't know whether the issue is ready, blocked, in progress or in review, so you set the status yourself, with whatever Linear access you have.

## Linear statuses

The status says what is true now. Set it from the facts, not from what the plan was.

The first row that fits decides.

| What is true | Status |
| --- | --- |
| It is finished | Done |
| It won't be done | Canceled |
| It is a map (labeled `wayfinder:map`) and has child issues | In Progress while a child is In Progress or In Review, otherwise Backlog |
| It is on hold | Backlog, with a note |
| The pull request whose merge will finish it is open and ready for review, not a draft | In Review, until the merge |
| Somebody has it and is working on it, or is waiting briefly to go on | In Progress |
| Nobody has assessed it yet | Triage |
| It can't start or go on | Backlog, with a note if it was started |
| Anything else: it can be started | Todo |

**Where to set it.** Set the status in Linear on the issue that is synced with exactly this issue's URL (`syncedWith` in Linear's tools). A plain link to the issue doesn't count. Without access to Linear, leave the status as it is and report the change that is due.

**Linear also moves issues by itself** when a linked pull request changes. Opening a draft, for example, can move an issue back to Todo. This happens a few seconds later. So after you open, convert, mark ready, merge, or close a pull request, wait a minute, read the issue's status, and set it again from the table.

**Assessing an issue takes it out of Triage.** When you label an issue as ready, set its status from the table in the same step. An issue waiting for information goes to Backlog. An issue with a `wayfinder:` label other than `wayfinder:map` counts as assessed, unless it is labeled `needs-triage`.

**Close an issue labeled `wontfix` as not planned,** and then check that it reads Canceled. If it reads Done, set it to Canceled.

**When your work has to wait,** write a comment that says what it waits for. If another issue blocks it, set the blocking link. If you can go on with another part, or the wait is short and you will go on yourself, keep the issue. Put it down if the work has stood still or will stand still for more than seven days, or if you won't go on and nobody takes it over from you. To put it down, say in the comment what is done, where it is, and what has to happen before the work goes on. Take your name off it. Then set the status from the table again. That is usually Backlog, but a ready pull request whose merge will finish the issue keeps it In Review, and a map follows its own row.

**A hold always puts the issue down,** with its note. If you put the issue down and its ready pull request is waiting for anything other than a review or the merge, give the issue a hold, or turn the pull request back to draft.

**When the last blocker is gone,** read the comment about the wait, and then set the status from the table. Don't count on an issue to move by itself.

**Read it back.** After each change, read the issue in both GitHub and Linear.

### Where the rules meet this tracker

- When you create an issue, set its status from the table in the same step: a Wayfinder map once it has its child issues, and a ticket once its blocking links are set. A new issue can take a moment to appear in Linear. Look again before you report it missing.
- A `wayfinder:` label doesn't show that an issue has been through triage. Where this project uses the `triage` skill, an incoming request counts as not assessed until that skill moves it on from `needs-triage`. Put that label on it on GitHub until then, whatever its Linear status. Here the status doesn't replace the label: the label is what tells the request from an assessed Wayfinder ticket.
- Before you close an issue as not planned, mark it as a duplicate, or set it to Canceled, look in GitHub and in Linear for open pull requests linked to it. Canceling an issue directly in Linear also closes the open pull requests that would close it or contribute to it, unless they are linked to another open issue too. If your change could close one, it is a decision checkpoint under the agent's autonomy policy: if it is already settled, carry on; otherwise leave the issue as it is and report what is waiting.
- To close an issue as not planned, post the explanation (see **Close** under Conventions), then run `gh issue close <number> --reason "not planned"`. On an already-closed issue this changes nothing, the reason included, and still exits 0.
- Status changes are hosted tracker writes. They go ahead unless the agent's autonomy policy holds those writes; while it does, report the status each issue should have.
- Leave Linear's settings as they are, automations included.
