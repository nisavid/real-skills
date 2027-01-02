---
name: setup-matt-pocock-skills
description: "Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before first use of the other engineering skills. Use when a repository needs issue tracker, triage label, or domain-document configuration for these skills."
---

# Setup Matt Pocock's Skills

Scaffold the per-repo configuration that the engineering skills assume:

- **Issue tracker**: where issues live (GitHub by default; local markdown is also supported out of the box)
- **Triage labels**: the strings used for the five canonical triage roles
- **Domain docs**: where `GLOSSARY.md` and ADRs live, and the consumer rules for reading them

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, collect the setup choices and settle the write checkpoints, then write.

## Process

Initializing Git, adding a remote, writing the generated configuration files, and migrating legacy glossary files are decision checkpoints (each naming the operation, target host, repository, or file paths, and what existing files or tracker state they touch). The agent's autonomy policy decides how each checkpoint is resolved. If a checkpoint is already settled, carry on; hold only what it leaves open, and report the proposed operation and target. Once the label choice and config writes are settled, creating missing configured labels on GitHub or GitLab goes ahead unless the agent's autonomy policy holds hosted tracker writes (when held, still write the config files, name the missing labels as pending, and note that skills applying them depend on their creation).

### 1. Explore

Look at the current repo to understand its starting state. Read whatever exists; don't assume:

- `git remote -v` and `.git/config`: is this a GitHub repo? Which one?
- `AGENTS.md` and `CLAUDE.md` at the repo root: does either exist? Is there already an `## Agent skills` section in either?
- `GLOSSARY.md` and `GLOSSARY-MAP.md` at the repo root, and the legacy `CONTEXT.md` / `CONTEXT-MAP.md`. For a legacy map, inspect its entries and identify the existing, independently established context directories and their mapped `CONTEXT.md` files. Do not treat a map entry alone as a resolved migration decision. Offer a migration plan covering the root files, mapped glossary files, map references, and `docs/agents/domain.md`.
- `docs/adr/` and any `src/*/docs/adr/` directories
- `docs/agents/`: does this skill's prior output already exist?
- `.scratch/`: a sign that a local-markdown issue tracker convention is already in use
- Is the `triage` skill installed? (a `triage` skill folder alongside this one, or `triage` in your available skills.) This decides whether Section B runs at all.
- Monorepo signals: a `pnpm-workspace.yaml`, a `workspaces` field in `package.json`, or a populated `packages/*` with its own `src/`. These are present only in a genuinely large multi-package repo; their absence means single-context, which is almost every repo.

### 2. Present findings and ask

Summarise what's present and what's missing. Then take the sections in order. One section, one answer, then the next.

Lead each section with the recommended answer so the user can accept it in a word. Give a one-line explainer only when the choice genuinely branches; skip the section entirely when exploration already settled it (Section B when `triage` isn't installed, Section C when there's no monorepo).

**Section A: Issue tracker.**

> Explainer: The "issue tracker" is where issues live for this repo. Skills like `to-tickets`, `triage`, and `to-spec` read from and write to it. They need to know whether to call `gh issue create`, write a markdown file under `.scratch/`, or follow some other workflow you describe. Pick the place you actually track work for this repo.

Default posture: these skills were designed for GitHub. If a `git remote` points at GitHub, propose that, and in the same proposal name GitHub with Linear for a repo whose issues sync to a Linear team; a plain yes means GitHub. If a `git remote` points at GitLab (`gitlab.com` or a self-hosted host), propose GitLab. Otherwise (or if the user prefers), offer:

- **GitHub**: issues live in the repo's GitHub Issues (uses the `gh` CLI)
- **GitHub with Linear**: issues live in the repo's GitHub Issues and sync to a Linear team, where people read their status
- **GitLab**: issues live in the repo's GitLab Issues (uses the [`glab`](https://gitlab.com/gitlab-org/cli) CLI)
- **Local markdown**: issues live as files under `.scratch/<feature>/` in this repo (good for solo projects or repos without a remote)
- **Other** (Jira, Azure DevOps, Linear without GitHub issue sync, etc.): ask the user to describe the workflow in one paragraph; the skill will record it as freeform prose

Record the choice in `docs/agents/issue-tracker.md`. The GitHub and GitLab templates carry a "PRs as a request surface" flag, defaulted **off**. Leave it off and don't raise it: a user who wants external PRs in the triage queue can flip the flag in the file later.

A GitHub or GitLab tracker needs a reachable project. Ask the user for the exact host and owner/project (including any GitLab subgroup); do not select a project by remote ordering. If no remote points to that host, ask for its URL, initialize Git if needed, and add it under an unused name (`origin` if free). Never replace an existing remote. Verify the selected project explicitly with `gh repo view <host/owner/repo>` or `glab repo view <project-url>`. If resolution fails, stop and explain what is missing.

Record the selected host and project in `docs/agents/issue-tracker.md`, and specialize the chosen template so every tracker operation targets that project explicitly. For GitHub set `GH_REPO` to the selected `[HOST/]OWNER/REPO` for each `gh` command, including `gh api` placeholders, and specify `--hostname` for API calls when needed. For GitLab pass `--repo <project-url>` to supported issue, MR, and label commands; for API calls use the selected host and project ID or URL-encoded full project path, not `:id` inferred from the checkout. Verify the target on the hosting service before any label or issue mutation; if an operation cannot target it explicitly, stop rather than infer another remote.

GitHub with Linear is a GitHub tracker, so everything here about GitHub applies to it. It also needs the team's names filled in on [issue-tracker-linear.md](./issue-tracker-linear.md):

1. Ask which Linear team the repository's issues sync to.
2. Read that team's statuses with whatever Linear access you have. Ask which of them matches each status the page names, proposing the closest. Without Linear access, ask the user for the names and mark them on the page as unverified.
3. Write the team's own names in place of the page's statuses, and the repository's own label names in place of `needs-triage` and `wontfix` (both from Section B's mapping, when that section runs).
4. If the team lacks one of these statuses, settle it now, so that no agent has to work it out later:
   - **No review status:** write the in-progress status wherever the page names the review status, the map row included. Where that row would then name it twice, name it once.
   - **No backlog status:** settle this one first. Ask the user which of the team's statuses to use as the backlog status, here and below, and write it wherever the page names the backlog status. Add under "Where the rules meet this tracker": "This team has no backlog status: an issue that is on hold, or can't start or go on, goes to `<chosen status>`, with a comment that says what holds it. That status alone doesn't show that an issue can be started: read its comments first."
   - **No triage status:** write the backlog status wherever the page names the triage status, but begin the "Assessing an issue" paragraph with "Assessing an issue can change its status." instead. Add one sentence under "Where the rules meet this tracker": "This team has no triage status: an issue that nobody has assessed goes to `<backlog status>`, with a comment that says it is still to be assessed."
   - **Any other status missing:** ask the user which of the team's statuses to use, and write it wherever the page names the missing one.

Change no Linear setting. If the repository's issues turn out not to sync to that team, report it and leave the sync to the user.

**Section B: Triage label vocabulary.** Skip this section entirely if the `triage` skill isn't installed (exploration told you), since an uninstalled skill needs no labels.

If it is installed, ask exactly one question:

> Do you want to keep the default triage labels? (recommended: **yes**)

The defaults are the five canonical roles, each label string equal to its name: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. On **yes**, write them as-is. Only if the user says no, usually because their tracker already uses other names (e.g. `bug:triage` for `needs-triage`), collect the overrides so `triage` applies existing labels instead of creating duplicates.

**Section C: Domain docs.** Default to **single-context** (one `GLOSSARY.md` + `docs/adr/` at the repo root). This fits almost every repo; write it without asking.

Offer **multi-context** (a root `GLOSSARY-MAP.md` pointing to per-context `GLOSSARY.md` files) only when exploration found monorepo signals. Then ask which layout they want.

### 3. Review drafts and settle write checkpoints

Present a draft of:

- The `## Agent skills` block to add to whichever of `CLAUDE.md` / `AGENTS.md` is being edited (see step 4 for selection rules)
- The contents of `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, and `docs/agents/triage-labels.md` (the last only when `triage` is installed)

Writing these files is a decision checkpoint under the agent's autonomy policy: if it is already settled, carry on; otherwise hold writing and leave the draft open for edits.

For legacy glossary migration, present every literal source and destination and the map and consumer-reference changes as a decision checkpoint before moving any file. Include each independently established context whose existing glossary is mapped by the legacy map. Resolve paths within the repository, reject absolute paths, traversal outside the repository, symlinks and ambiguous or duplicate mappings, and stop for missing sources or existing destinations; never overwrite or merge a destination. Do not follow an arbitrary map entry outside the selected contexts. If this migration checkpoint is already settled by the agent's autonomy policy, carry on; while it is left open, leave all files untouched and report the proposed moves. When settled, use `git mv` for tracked files and a non-overwriting move for untracked files, preserving their contents. Rename selected root `CONTEXT.md` and `CONTEXT-MAP.md` files to `GLOSSARY.md` and `GLOSSARY-MAP.md`, rename mapped `CONTEXT.md` files to `GLOSSARY.md`, update only the matching entries in the root map, and update the selected consumer configuration. If validation fails, leave the files untouched and explain the conflict.

### 4. Write

**Pick the file to edit:**

- If `CLAUDE.md` exists, edit it.
- Else if `AGENTS.md` exists, edit it.
- If neither exists, ask the user which one to create; don't pick for them.

Never create `AGENTS.md` when `CLAUDE.md` already exists (or vice versa); always edit the one that's already there.

If an `## Agent skills` block already exists in the chosen file, update its contents in-place rather than appending a duplicate. Don't overwrite user edits to the surrounding sections.

The block:

```markdown
## Agent skills

### Issue tracker

[one-line summary of where issues are tracked]. See `docs/agents/issue-tracker.md`.

### Triage labels

[one-line summary of the label vocabulary]. See `docs/agents/triage-labels.md`.

### Domain docs

[one-line summary of layout: "single-context" or "multi-context"]. See `docs/agents/domain.md`.
```

Include the `### Triage labels` sub-block, and write `docs/agents/triage-labels.md`, only when `triage` is installed and Section B ran. When it isn't, both are omitted.

For GitHub with Linear, write this `### Issue tracker` sub-block instead. It puts the status rule where every agent reads it:

```markdown
### Issue tracker

Issues are tracked in GitHub Issues and sync to Linear team `<team name and key>`.

An issue's Linear status is part of the work. Update it in the same step when you mark an issue ready, start, stop, hand over, open a pull request, mark one ready for review, turn one back to draft, merge or close one, or finish, and when you find the issue blocked. `docs/agents/issue-tracker.md` says which status to set and how.
```

When Section B ran on GitHub or GitLab and the label choice and config writes are settled, create each configured label the selected tracker lacks (`gh label create` / `glab label create`), using the explicit target recorded above, unless the agent's autonomy policy holds hosted tracker writes (when held, leave label creation pending without holding the config file writes below).

Then write the docs files using the seed templates in this skill folder as a starting point:

- [issue-tracker-github.md](./issue-tracker-github.md): GitHub issue tracker
- [issue-tracker-linear.md](./issue-tracker-linear.md): GitHub with Linear only; append it to the GitHub template, with its names filled in as Section A says
- [issue-tracker-gitlab.md](./issue-tracker-gitlab.md): GitLab issue tracker
- [issue-tracker-local.md](./issue-tracker-local.md): local-markdown issue tracker
- [triage-labels.md](./triage-labels.md): label mapping (only if `triage` is installed)
- [domain.md](./domain.md): domain doc consumer rules + layout

For "other" issue trackers, write `docs/agents/issue-tracker.md` from scratch using the user's description.

### 5. Done

Report setup complete only when no checkpoint or hosted write is held. When complete, tell the user which engineering skills will now read from these files, and mention that `docs/agents/*.md` can be edited directly later (re-running this skill is only necessary to switch issue trackers or restart from scratch). If any checkpoint remains open or a hosted write is held, report what was written and what is still pending (such as Git initialization, remote setup, config file writes, legacy glossary migration, or label creation). When label creation is pending, name the missing labels and note that skills applying them depend on their creation.
