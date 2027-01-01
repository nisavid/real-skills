# The canonical install block

One install story, one wording. `README.md`, `.changeset/*`, and every page under `docs/` must say **this** and nothing else. Change it here first, then propagate.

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

## Managed installs first

Lead with installs that update themselves. Fall back to skills.sh, labelled "manual updates", only for agents that have no such install. Call a route managed only if it updates without the user running a command. Put any one-time opt-in beside its install command. Never promise "instant".

Claude Code installs from its official marketplace, `claude-plugins-official`. The Codex and Copilot CLI routes use Matt Pocock's upstream `mattpocock/skills` marketplace; the VS Code route selects that upstream repository directly. The release notes describe qualification of any available <picture><source media="(prefers-color-scheme: dark)" srcset="https://github.com/user-attachments/assets/e4e4f5c3-9a39-4bc1-9571-2d0d2deac8e7"><img alt="" src="https://github.com/user-attachments/assets/93a83815-c2b0-4b03-8e85-f3a66c993c7b" width="18" height="18" align="absmiddle"></picture>&nbsp;Real Skills [Leashed] release. The upstream Release workflow runs `npm run version`, which copies the version from `package.json` to `.claude-plugin/plugin.json`.

| Agent         | Route                            | Updates itself?                                                  |
| ------------- | -------------------------------- | ---------------------------------------------------------------- |
| Claude Code   | `@claude-plugins-official`       | Yes, by default                                                  |
| Codex         | `@mattpocock` marketplace        | Yes, at startup, by default                                      |
| Copilot CLI   | `@mattpocock` marketplace        | Yes, after a one-time `autoUpdate: true`                         |
| VS Code       | Chat: Install Plugin From Source | Yes, daily, by default                                           |
| Gemini CLI    | `gemini skills install` (copies) | No. A Gemini extension would need a flat `skills/<name>/` layout |
| Everyone else | skills.sh                        | No. Run `npx skills update`, and re-run `add` for new skills     |

Sources (2026-10-08): Codex `core-plugins/src/manager.rs`; Copilot [cli-config-dir-reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference); VS Code `pluginAutoUpdate.ts`; Gemini `skillLoader.ts`.

Nobody has run Auggie, Droid, Qwen or Goose against this repo, so they stay on skills.sh until someone does.

## Claude Code

<canonical-block name="claude-code">

```bash
claude plugin install mattpocock-skills@claude-plugins-official
```

Updates itself by default.

</canonical-block>

## Codex

<canonical-block name="codex">

```bash
codex plugin marketplace add mattpocock/skills
codex plugin add mattpocock-skills@mattpocock
```

Updates itself at startup.

</canonical-block>

## GitHub Copilot (CLI and VS Code)

Use the marketplace, not `copilot plugin install mattpocock/skills`. Copilot has deprecated direct repo installs, and they can't auto-update. The `extraKnownMarketplaces` entry follows the documented schema, but nobody has run it yet.

<canonical-block name="copilot">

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

</canonical-block>

## Gemini CLI

Gemini doesn't read `.claude-plugin`, and `--path` takes one bucket. One install per promoted bucket gives exactly the promoted set (27 skills, verified 2026-10-07).

<canonical-block name="gemini">

Back up any matching skill directories with local edits before installing or updating; Gemini CLI may replace them.

```bash
gemini skills install https://github.com/mattpocock/skills.git --path skills/engineering
gemini skills install https://github.com/mattpocock/skills.git --path skills/productivity
```

Re-run both commands to update.

</canonical-block>

## Every other agent, or editable files (skills.sh)

`-a` preselects the agent. Prefer skills.sh to an agent's own repo installer, such as `amp skill add` or `pi install git:…`, because those also pull in `misc/` and `in-progress/`. `npx skills update` skips skills added upstream since `add`, so the block tells users to re-run `add`.

<canonical-block name="other-agents">

```bash
npx skills@latest add mattpocock/skills
```

To select an agent explicitly, add `-a` followed by its name, for example `-a cursor`.

When the installer asks which skills to take, include `setup-matt-pocock-skills`. To update, run `npx skills@latest update`, and re-run `add` to pick up new skills.

</canonical-block>

Use the single-skill form wherever one skill is named on its own. `docs/` pages don't use this block, because ai-hero renders the install widget above the page body. See [writing-docs.md](./writing-docs.md).

<canonical-block name="skills-sh-one-skill">

```bash
npx skills@latest add mattpocock/skills --skill=<name>
```

```bash
npx skills@latest update <name>
```

</canonical-block>

`skills@latest` is the pinned spelling everywhere.

## The two routes are exclusive

The plugin is a managed, read-only bundle you subscribe to. skills.sh writes files you own and edit. Installing both leaves the user with every skill twice: always say "pick one".
