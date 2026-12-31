<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/nocturne/windflower.dark.svg">
    <img alt="[Leashed]" src="assets/real-skills-editions/nocturne/windflower.light.svg" width="120" height="120">
  </picture>
  &nbsp;
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/nocturne/nested-bloom.dark.svg">
    <img alt="[Unleashed]" src="assets/real-skills-editions/nocturne/nested-bloom.light.svg" width="120" height="120">
  </picture>
</p>

<h1 align="center">Real Skills</h1>

<p align="center">
  <strong>A maintained package of Matt Pocock's skills.</strong><br>
  Call a workflow by name, or let your agent pick it up mid-task.
</p>

<p align="center">
  <a href="https://github.com/nisavid/real-skills/releases"><img alt="[Leashed] available for ChatGPT and Claude" src="https://img.shields.io/badge/%5BLeashed%5D-ChatGPT%20%2B%20Claude-24664a"></a>
  <a href="https://github.com/nisavid/real-skills/issues/152"><img alt="[Unleashed] is in qualification" src="https://img.shields.io/badge/%5BUnleashed%5D-In%20qualification-88500d"></a>
</p>

Real Skills is an independent fork of [Matt Pocock's Skills for Real Engineers](https://github.com/mattpocock/skills), which we keep packaged and installable. Beyond that, we're adding workflows where the collection has gaps and refining how they fit together as your agent takes a task from first question through planning, implementation, and follow-up. The collection keeps its [MIT license](LICENSE).

## Choose an edition

**<picture><source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/wake/windflower.dark.svg"><img alt="" src="assets/real-skills-editions/wake/windflower.light.svg" width="18" height="18" align="absmiddle"></picture>&nbsp;[Leashed]** packages the familiar workflows with Matt's invocation rules and the fork's fixes. Call `grill-with-docs` yourself when you're ready to pressure-test a design.

**<picture><source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/wake/nested-bloom.dark.svg"><img alt="" src="assets/real-skills-editions/wake/nested-bloom.light.svg" width="18" height="18" align="absmiddle"></picture>&nbsp;[Unleashed]** lets your agent select any active skill during a task. We're also refining how its planning and triage skills track decisions and next steps, so another session can see what to pick up.

This branch, `leashed`, carries <picture><source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/wake/windflower.dark.svg"><img alt="" src="assets/real-skills-editions/wake/windflower.light.svg" width="18" height="18" align="absmiddle"></picture>&nbsp;[Leashed]. <picture><source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/wake/nested-bloom.dark.svg"><img alt="" src="assets/real-skills-editions/wake/nested-bloom.light.svg" width="18" height="18" align="absmiddle"></picture>&nbsp;[Unleashed] is on `main`. Skill links on this page open the [Leashed] versions; for the [Unleashed] versions, see `main`. `main` carried [Leashed] before, so if you cloned this repository or linked its skills from a clone, following `main` now gives you [Unleashed]. To stay on [Leashed], follow this branch instead.

The [changelog](CHANGELOG.md) tracks the fork's changes by release.

The plugin IDs are `real-skills-leashed` and `real-skills-unleashed`. Skills call each other by name, so keep one provider active for this collection in each harness, including any standalone copies.

## Install <picture><source media="(prefers-color-scheme: dark)" srcset="https://github.com/user-attachments/assets/1f9537c4-b869-4b75-9965-d077385a8418"><img alt="" src="https://github.com/user-attachments/assets/83129a26-06af-41a2-bfc7-9f2b1d0af0fe" width="32" height="32" align="absmiddle"></picture>&nbsp;Real Skills [Leashed]

<picture><source media="(prefers-color-scheme: dark)" srcset="https://github.com/user-attachments/assets/e4e4f5c3-9a39-4bc1-9571-2d0d2deac8e7"><img alt="" src="https://github.com/user-attachments/assets/93a83815-c2b0-4b03-8e85-f3a66c993c7b" width="18" height="18" align="absmiddle"></picture>&nbsp;Real Skills [Leashed] is released as two plugin archives, one for ChatGPT and one for Claude. Download the archive for your provider from the latest [Leashed] release on the [Real Skills releases](https://github.com/nisavid/real-skills/releases) page. Its release notes say how the archives were tested and what that testing does not cover.

**ChatGPT**

1. Open **Plugins** in ChatGPT on the web.
2. Select **Add ZIP file**.
3. Choose the Agent Plugins ZIP.

This works when the upload option is available to you. In a managed workspace, you also need upload permission. These steps come from OpenAI's [Plugins in ChatGPT](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) page, and this project has not checked them in ChatGPT.

**Claude**

1. Select **Plugins** in the sidebar. If your sidebar shows **Customize**, select it, then **Plugins**.
2. Choose **Add** (or **New**), then **Upload plugin**.
3. Select the Claude ZIP and choose **Upload**.

These steps come from Anthropic's [plugins overview](https://claude.com/docs/plugins/overview), and this project has not checked the menu and button names in Claude.

If you already have an earlier installation, keep it until you have verified the replacement. During verification, disable other active providers of the same skills if the provider supports it; overlapping providers can make it unclear which instructions were used. Each harness needs one selected provider for these skill names at all times, not only during verification, because the skills call each other by bare name. Otherwise a chain can continue in another provider's version of a skill, or be refused by it. This release uses a different plugin identity, and update or coexistence behavior depends on the provider.

This repository is also a plugin marketplace named `real-skills`. It offers [Leashed] alone, at the release its catalog points to, which can briefly be older than the latest [Leashed] release on the releases page. In Claude Code 2.1.292 or later, one command installs [Leashed] from the marketplace:

```bash
claude plugin install real-skills-leashed --marketplace nisavid/real-skills
```

To see which version of [Leashed] you have, run `claude plugin list`. Claude Code leaves auto-update off by default for third-party marketplaces like this one. To turn it on, run `/plugin` in a Claude Code session, open the **Marketplaces** tab, select `real-skills`, and turn on auto-update, as Anthropic's [Keep plugins updated](https://code.claude.com/docs/en/plugins/install#keep-plugins-updated) section describes.

This project has installed [Leashed] this way in a fresh Claude Code profile. This project has not checked using the skills from that installation, turning on auto-update, or updating [Leashed] to a later release.

## Install <picture><source media="(prefers-color-scheme: dark)" srcset="https://github.com/user-attachments/assets/28ca4da0-b526-43bd-915b-acf057232709"><img alt="" src="https://github.com/user-attachments/assets/f45398b0-0999-4ea0-9a95-2f769a1027e8" width="32" height="32" align="absmiddle"></picture>&nbsp;Real Skills [Unleashed]

<picture><source media="(prefers-color-scheme: dark)" srcset="https://github.com/user-attachments/assets/ec8dfd7c-1d34-4dbc-a75d-c9285a284930"><img alt="" src="https://github.com/user-attachments/assets/d3d4c3be-8071-400f-b3d6-4b03d4047448" width="18" height="18" align="absmiddle"></picture>&nbsp;Real Skills [Unleashed] has no release yet, and the `real-skills` marketplace does not list it. When an [Unleashed] release appears on the [Real Skills releases](https://github.com/nisavid/real-skills/releases) page, check its release notes for the install routes it supports and how they were tested.

## Start here

Once an edition is installed, run [`setup-matt-pocock-skills`](skills/engineering/setup-matt-pocock-skills/SKILL.md) once in each repository where you want the engineering workflows. It asks where you track issues, which labels you use for triage, and where your project's domain docs live.

Not sure which skill fits a task? Invoke [`ask-matt`](skills/engineering/ask-matt/SKILL.md).

The sections below retain Matt's introduction, installation guidance, and descriptions of the original collection. First-person references in that material refer to Matt. The installation commands are for upstream, not this fork. The skill descriptions below are upstream's too, except the `probing` entry, which this fork adds and describes. Where the `implement` and `implement-spec` summaries close out with `/code-review`, this fork's skills call this collection's own `code-review` skill. Where it was installed as a plugin, they use the plugin-qualified name the skill was loaded under (`<plugin>:code-review`), because a harness built-in that shares the bare name is a different review.

## The original collection

[![skills.sh](https://skills.sh/b/mattpocock/skills)](https://skills.sh/mattpocock/skills)

My agent skills that I use every day to do real engineering - not vibe coding.

Developing real applications is hard. Approaches like GSD, BMAD, and Spec-Kit try to help by owning the process. But while doing so, they take away your control and make bugs in the process hard to resolve.

These skills are designed to be small, easy to adapt, and composable. They work with any model. They're based on decades of engineering experience. Hack around with them. Make them your own. Enjoy.

If you want to keep up with changes to these skills, and any new ones I create, you can join ~60,000 other devs on my newsletter:

[Sign Up To The Newsletter](https://www.aihero.dev/s/skills-newsletter)

The installation instructions below install Matt Pocock's upstream [Skills for Real Engineers](https://github.com/mattpocock/skills). See [Matt's skill documentation](https://www.aihero.dev/skills) for guides to the original workflows. The release notes describe qualification of any available <picture><source media="(prefers-color-scheme: dark)" srcset="https://github.com/user-attachments/assets/e4e4f5c3-9a39-4bc1-9571-2d0d2deac8e7"><img alt="" src="https://github.com/user-attachments/assets/93a83815-c2b0-4b03-8e85-f3a66c993c7b" width="18" height="18" align="absmiddle"></picture>&nbsp;Real Skills [Leashed] release.

## Installation (30-second setup)

A plugin updates itself. [skills.sh](https://skills.sh/mattpocock/skills) copies editable files into your project, and you update them by hand. Pick one per agent, because installing both gives you every skill twice.

### 1. Get the skills

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin install mattpocock-skills@claude-plugins-official
```

Updates itself by default.

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add mattpocock/skills
codex plugin add mattpocock-skills@mattpocock
```

Updates itself at startup.

</details>

<details>
<summary><strong>GitHub Copilot</strong> (CLI and VS Code)</summary>

```bash
copilot plugin marketplace add mattpocock/skills
copilot plugin install mattpocock-skills@mattpocock
```

Then, once, add to `~/.copilot/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "mattpocock": { "source": { "source": "github", "repo": "mattpocock/skills" }, "autoUpdate": true }
  }
}
```

In VS Code, run **Chat: Install Plugin From Source** and enter `https://github.com/mattpocock/skills`. It updates daily.

</details>

<details>
<summary><strong>Gemini CLI</strong> (manual updates)</summary>

Back up any matching skill directories with local edits before installing or updating; Gemini CLI may replace them.

```bash
gemini skills install https://github.com/mattpocock/skills.git --path skills/engineering
gemini skills install https://github.com/mattpocock/skills.git --path skills/productivity
```

Re-run both commands to update.

</details>

<details>
<summary><strong>Any other agent, or editable files</strong> (manual updates)</summary>

```bash
npx skills@latest add mattpocock/skills
```

To select an agent explicitly, add `-a` followed by its name, for example `-a cursor`.

When the installer asks which skills to take, include `setup-matt-pocock-skills`. To update, run `npx skills@latest update`, and re-run `add` to pick up new skills.

</details>

### 2. Run `/setup-matt-pocock-skills`

In your agent, run it once per repo. It will:

- Ask you which issue tracker you want to use (GitHub, GitLab, local files, or anything else you describe)
- Ask you what labels you apply to tickets when you triage them (`/triage` uses labels)
- Ask you where you want to save any docs we create

### 3. Bam - you're ready to go.

## Why These Skills Exist

I built these skills as a way to fix common failure modes I see with Claude Code, Codex, and other coding agents.

### #1: The Agent Didn't Do What I Want

> "No-one knows exactly what they want"
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**. The most common failure mode in software development is misalignment. You think the dev knows what you want. Then you see what they've built - and you realize it didn't understand you at all.

This is just the same in the AI age. There is a communication gap between you and the agent. The fix for this is a **grilling session** - getting the agent to ask you detailed questions about what you're building.

**The Fix** is to use:

- [`/grill-me`](./skills/productivity/grill-me/SKILL.md) - for non-code uses
- [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md) - same as [`/grill-me`](./skills/productivity/grill-me/SKILL.md), but adds more goodies (see below)

These are my most popular skills. They help you align with the agent before you get started, and think deeply about the change you're making. Use them _every_ time you want to make a change.

### #2: The Agent Is Way Too Verbose

> With a ubiquitous language, conversations among developers and expressions of the code are all derived from the same domain model.
>
> Eric Evans, [Domain-Driven-Design](https://www.amazon.co.uk/Domain-Driven-Design-Tackling-Complexity-Software/dp/0321125215)

**The Problem**: At the start of a project, devs and the people they're building the software for (the domain experts) are usually speaking different languages.

I felt the same tension with my agents. Agents are usually dropped into a project and asked to figure out the jargon as they go. So they use 20 words where 1 will do.

**The Fix** for this is a shared language. It's a document that helps agents decode the jargon used in the project.

<details>
<summary>
Example
</summary>

Here's an example [glossary](https://github.com/mattpocock/course-video-manager/blob/076a5a7a182db0fe1e62971dd7a68bcadf010f1c/CONTEXT.md) (still named `CONTEXT.md` at that pinned commit, from before the skills renamed the convention), from my `course-video-manager` repo. Which one is easier to read?

- **BEFORE**: "There's a problem when a lesson inside a section of a course is made 'real' (i.e. given a spot in the file system)"
- **AFTER**: "There's a problem with the materialization cascade"

This concision pays off session after session.

</details>

This is built into [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md). It's a grilling session, but that helps you build a shared language with the AI, and document hard-to-explain decisions in ADR's.

It's hard to explain how powerful this is. It might be the single coolest technique in this repo. Try it, and see.

> [!TIP]
> A shared language has many other benefits than reducing verbosity:
>
> - **Variables, functions and files are named consistently**, using the shared language
> - As a result, the **codebase is easier to navigate** for the agent
> - The agent also **spends fewer tokens on thinking**, because it has access to a more concise language

### #3: The Code Doesn't Work

> "Always take small, deliberate steps. The rate of feedback is your speed limit. Never take on a task that’s too big."
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**: Let's say that you and the agent are aligned on what to build. What happens when the agent _still_ produces crap?

It's time to look at your feedback loops. Without feedback on how the code it produces actually runs, the agent will be flying blind.

**The Fix**: You need the usual tranche of feedback loops: static types, browser access, and automated tests.

For automated tests, a red-green-refactor loop is critical. This is where the agent writes a failing test first, then fixes the test. This helps give the agent a consistent level of feedback that results in far better code.

I've built a **[`/tdd`](./skills/engineering/tdd/SKILL.md) skill** you can slot into any project. It encourages red-green-refactor and gives the agent plenty of guidance on what makes good and bad tests.

For debugging, I've also built a **[`/diagnosing-bugs`](./skills/engineering/diagnosing-bugs/SKILL.md)** skill that wraps best debugging practices into a disciplined loop, gated phase by phase.

### #4: We Built A Ball Of Mud

> "Invest in the design of the system _every day_."
>
> Kent Beck, [Extreme Programming Explained](https://www.amazon.co.uk/Extreme-Programming-Explained-Embrace-Change/dp/0321278658)

> "The best modules are deep. They allow a lot of functionality to be accessed through a simple interface."
>
> John Ousterhout, [A Philosophy Of Software Design](https://www.amazon.co.uk/Philosophy-Software-Design-2nd/dp/173210221X)

**The Problem**: Most apps built with agents are complex and hard to change. Because agents can radically speed up coding, they also accelerate software entropy. Codebases get more complex at an unprecedented rate.

**The Fix** for this is a radical new approach to AI-powered development: caring about the design of the code.

This is built in to every layer of these skills:

- [`/to-spec`](./skills/engineering/to-spec/SKILL.md) quizzes you about which modules you're touching before creating a spec

And crucially, [`/improve-codebase-architecture`](./skills/engineering/improve-codebase-architecture/SKILL.md) surveys a codebase for deepening opportunities and hands you the candidates. I recommend running it on your codebase once every few days. It is a survey, not a rescue: on a genuinely old codebase it will find real candidates, but it won't untangle the mud for you.

### Summary

Software engineering fundamentals matter more than ever. These skills are my best effort at condensing these fundamentals into repeatable practices, to help you ship the best apps of your career. Enjoy.

## Reference

These split on one axis: who can invoke them. **User-invoked** skills are reachable only when you type them (e.g. `/grill-me`); their job is to orchestrate. **Model-invoked** skills can be invoked by you _or_ reached for automatically by the agent when the task fits; they hold the reusable discipline. A user-invoked skill may invoke model-invoked skills, but never another user-invoked one.

### Engineering

Skills I use daily for code work.

**User-invoked**

- **[ask-matt](./skills/engineering/ask-matt/SKILL.md)**: Ask which skill or flow fits your situation. A router over the user-invoked skills in this repo.
- **[grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md)**: Grilling session that also builds your project's domain model, sharpening terminology and updating `GLOSSARY.md` and ADRs inline.
- **[triage](./skills/engineering/triage/SKILL.md)**: Move issues through a state machine of triage roles.
- **[improve-codebase-architecture](./skills/engineering/improve-codebase-architecture/SKILL.md)**: Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick.
- **[setup-matt-pocock-skills](./skills/engineering/setup-matt-pocock-skills/SKILL.md)**: Configure this repo for the engineering skills (issue tracker, triage labels, domain doc layout). Run once per repo before using the other engineering skills.
- **[to-spec](./skills/engineering/to-spec/SKILL.md)**: Turn the current conversation into a spec and publish it to the issue tracker. No interview, just synthesizes what you've already discussed.
- **[to-tickets](./skills/engineering/to-tickets/SKILL.md)**: Break any plan, spec, or conversation into a set of tracer-bullet tickets, each declaring its blocking edges, written as text in a local file, or as native blocking links on a real tracker.
- **[implement](./skills/engineering/implement/SKILL.md)**: Build the work described by a spec or set of tickets, driving `/tdd` at pre-agreed seams and closing out with `/code-review` before committing.
- **[implement-spec](./skills/engineering/implement-spec/SKILL.md)**: Implement a whole spec on one integration branch. Works the tickets as a task graph, running implementer subagents across the ready frontier for maximum concurrency, then closes out with `/code-review`.
- **[wayfinder](./skills/engineering/wayfinder/SKILL.md)**: Plan a huge chunk of work, more than one agent session can hold, as a shared map of decision tickets on the issue tracker, and resolve them one at a time until the way to the destination is clear.
- **[retro](./skills/engineering/retro/SKILL.md)**: Suggest improvements to the coding agent's environment (navigation, automated checks, coding standards, steering files, tooling) after a session, most severe first.

**Model-invoked**

- **[prototype](./skills/engineering/prototype/SKILL.md)**: Build a throwaway prototype to answer a design question, either a single shareable HTML file for state/logic questions, or several radically different UI variations toggleable from one route.
- **[probing](./skills/engineering/probing/SKILL.md)**: Discover behavior or test a hypothesis through direct observation and return the result to discovery, design, or TDD.
- **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)**: Disciplined diagnosis loop for hard bugs and performance regressions: build a feedback loop that goes red on this bug → minimise → hypothesise → instrument → fix → regression-test.
- **[research](./skills/engineering/research/SKILL.md)**: Investigate a question against high-trust primary sources and capture the findings as a cited Markdown file in the repo, run as a background agent.
- **[tdd](./skills/engineering/tdd/SKILL.md)**: Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[domain-modeling](./skills/engineering/domain-modeling/SKILL.md)**: Actively build and sharpen a project's domain model: challenge terms against the glossary, stress-test with edge-case scenarios, and update `GLOSSARY.md` and ADRs inline.
- **[codebase-design](./skills/engineering/codebase-design/SKILL.md)**: Shared discipline and vocabulary for designing deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface.
- **[code-review](./skills/engineering/code-review/SKILL.md)**: Two-axis review of the diff since a fixed point: **Standards** (does it follow the repo's coding standards, plus a Fowler smell baseline?) and **Spec** (does it faithfully implement the originating issue/spec?), run as parallel sub-agents so neither pollutes the other.
- **[pr](./skills/engineering/pr/SKILL.md)**: The shape a pull request body should take: a summary as the smallest visual that makes the change clear, before/after evidence that it works, and a merge-danger call (one-way or two-way door, plus blast radius).
- **[wizard](./skills/engineering/wizard/SKILL.md)**: Generate an interactive bash wizard that walks a human through steps only they can perform: provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover.

### Productivity

General workflow tools, not code-specific.

**User-invoked**

- **[grill-me](./skills/productivity/grill-me/SKILL.md)**: Get relentlessly interviewed about a plan or design until every branch of the design tree is resolved.
- **[handoff](./skills/productivity/handoff/SKILL.md)**: Compact the current conversation into a handoff document so another agent can continue the work.
- **[teach](./skills/productivity/teach/SKILL.md)**: Teach the user a new skill or concept over multiple sessions, using the current directory as a stateful teaching workspace.
- **[to-questionnaire](./skills/productivity/to-questionnaire/SKILL.md)**: Turn a decision you can't answer alone into a Markdown questionnaire for the one person who can, filled in async, or together over a meeting. It grills you about the send (who it's for, what you need back), not the subject.
- **[wait-what](./skills/productivity/wait-what/SKILL.md)**: Fire this the moment a message doesn't land. The agent re-pitches it with the context you're missing, in plain English, using your `GLOSSARY.md` vocabulary.

**Model-invoked**

- **[grilling](./skills/productivity/grilling/SKILL.md)**: Interview the user relentlessly about a plan, decision, or idea until every branch of the design tree is resolved. The reusable interview primitive behind `grill-me`, `grill-with-docs`, `triage`, `wayfinder` and `improve-codebase-architecture`.
- **[writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md)**: Writing documents for agents: skills, AGENTS.md/CLAUDE.md, and any doc an agent reaches by a pointer.

## Artwork credits

**Windflower**, the <picture><source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/wake/windflower.dark.svg"><img alt="" src="assets/real-skills-editions/wake/windflower.light.svg" width="18" height="18" align="absmiddle"></picture>&nbsp;[Leashed] mark, and **Nested Bloom**, the <picture><source media="(prefers-color-scheme: dark)" srcset="assets/real-skills-editions/wake/nested-bloom.dark.svg"><img alt="" src="assets/real-skills-editions/wake/nested-bloom.light.svg" width="18" height="18" align="absmiddle"></picture>&nbsp;[Unleashed] mark, are by Ivan D Vasin. See the [CC BY 4.0 artwork notice](assets/real-skills-editions/ARTWORK-NOTICE.md) for attribution and reuse terms.
