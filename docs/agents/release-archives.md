# Build and verify Real Skills release archives

Use this procedure when preparing the portable agent-plugins and Claude release ZIPs. For native repository packaging, use [the native package procedure](plugin-packaging.md). Ordinary skill use does not invoke either release build.

Gather the shared inputs below. Then follow [Build a named release](#build-a-named-release) for a release or [Prepare a test snapshot](#prepare-a-test-snapshot) for a test build.

## Shared inputs

This procedure produces ZIPs for either `real-skills-leashed` or `real-skills-unleashed`, selected by the source. Pin the source revision independently of the reviewed procedure and builder revision. The checkout containing the procedure and builder need not be the selected edition.

Read `package.json`, `.claude-plugin/plugin.json`, and `.codex-plugin/plugin.json` in the selected source checkout. Require object-valued manifests, matching `version` fields, and matching `name` fields of either `real-skills-leashed` or `real-skills-unleashed`. Require the native manifest's `interface` to be an object. When the Claude manifest declares an `icon`, require the native interface's `logo` to name the same valid asset path in that source checkout. Require `composerIcon` to name the asset path that `assets/icon-placements.json` selects when that file is present, and the same path otherwise. Complete absence of the icon, both interface references, and the placement sidecar is allowed. Partial or inconsistent icon references stop preparation.

Load this procedure and `scripts/build-release-archives.py` from their reviewed procedure revision. Record that revision separately from the pinned source commit: the source commit supplies package data, while the procedure revision supplies the builder and instructions. Preserve the reviewed builder bytes. Its `build(raw, expected_sha256, revision, base, release)` boundary requires Python 3 and PyYAML; record the actual Python, PyYAML, Git, and gzip versions used.

Select a full, lowercase, 40-character Git source commit, its expected source-tar SHA-256, and the incorporated upstream base version `M.m.U`. Verify the upstream release tag and commit independently, then account for every difference between that tagged source and the candidate, including the approved fork changes. The supplied base and ancestry cannot establish that provenance.

Use a gzip-compressed Git tar with root `real-skills-<full SHA>/` and `tar.umask=0022`. The builder also accepts historical inputs rooted at `mattpocock-skills-<full SHA>/`. Every member must share one of these roots and the selected full source commit. Bind the expected hash to the exact input bytes. Changing the prefix changes that hash. Retain historical tar bytes and their recorded hashes for replay. Establish Git origin separately.

Treat manifests, skills, supporting files, and license text as data. Execute only the reviewed builder and verification tools. Preserve upstream skill bytes and invocation settings.

When changing the manual archive builder or its tests, install pytest and PyYAML and run the relevant builder tests in `tests/release_archive`. Require the tests to pass before using the changed builder.

## Build a named release

Allocate one release version for both archives and all supported surfaces using `M.m.P+from.M.m.U`. For the same major/minor line, set `P` to one more than the greater of the highest previously exposed fork patch in that line and `U`. For a new higher major/minor line with no exposed fork release, use `U + 1`. Check the release and account records for previously exposed versions, retain the evidence, and stop if that inventory or the upstream baseline is uncertain. The builder checks the supplied base and release relationship. Establish the highest previously exposed fork patch from the records. Reuse the allocated version across formats and surfaces. A consumer-specific exception requires evidence that the uniform version cannot work. The release version must already be present in the reviewed source commit and is retained in generated artifacts. Determine downstream compatibility separately.

In the selected edition's source checkout, before freezing the release source, write the allocated full release version to `package.json`, run `node scripts/sync-plugin-version.mjs` to synchronize the Claude manifest, and run `npm run build-plugin-package` to regenerate the Codex manifest. Verify that all three versions equal the allocation, retain the promoted skill bytes and invocation settings, and run the native package procedure. Commit and independently review the resulting release candidate before using it as the source commit. Qualify repository-marketplace installation and updates separately for each selected harness.

The release commit's own catalogs still pin an earlier release, so a marketplace added at that commit does not serve the new one. Qualify the repository marketplace in this order:

1. Publish the GitHub release and complete its archive checks.
2. Move the pin in both catalogs to the release commit in a reviewed change, under [the catalog pin rule](plugin-packaging.md).
3. From the commit that holds the moved pin, not the release commit, qualify installation and updates. Confirm that the installed version is the new release.

Run the following Bash block from the checkout containing the reviewed procedure and builder. Supply the five required environment variables named below. To replay a retained tar, also set `SOURCE_TAR` to its absolute path; the block copies those bytes into the new output directory. With `SOURCE_TAR` unset or empty, it generates a tar with the canonical `real-skills-<full SHA>/` root. `OUTPUT_DIR` must name a new directory outside the checkout; keep the source commit available in this checkout's Git object database. Set `SOURCE_SHA256` from the retained, independently identified source tar, rather than deriving it inside this invocation. If preparing that tar for the first time, generate it with the same Git archive and gzip command, record its hash and source provenance, and use those fixed bytes for verification.

```bash
set -euo pipefail
: "${SOURCE_COMMIT:?full source commit required}"
: "${SOURCE_SHA256:?expected source tar SHA-256 required}"
: "${BASE_VERSION:?base version required}"
: "${RELEASE_VERSION:?release version required}"
: "${OUTPUT_DIR:?new output directory required}"
test "$(git rev-parse --verify "${SOURCE_COMMIT}^{commit}")" = "$SOURCE_COMMIT"
plugin_name=$(git cat-file blob "${SOURCE_COMMIT}:package.json" | python3 -c 'import json, sys; print(json.load(sys.stdin)["name"])')
procedure_revision=$(git rev-parse HEAD)
builder="$PWD/scripts/build-release-archives.py"
git cat-file blob "${procedure_revision}:scripts/build-release-archives.py" | cmp - "$builder"
mkdir -- "$OUTPUT_DIR"
output=$(cd -- "$OUTPUT_DIR" && pwd)
printf '%s\n' "$procedure_revision" > "$output/procedure-revision.txt"
sha256sum -- "$builder" > "$output/builder.sha256"
{
  python3 --version
  python3 -c 'import yaml; print("PyYAML", yaml.__version__)'
  git --version
  gzip --version
} > "$output/tool-versions.txt"
if [ -n "${SOURCE_TAR:-}" ]; then
  cp -- "$SOURCE_TAR" "$output/source.tar.gz"
else
  git -c tar.umask=0022 archive --format=tar \
    --prefix="real-skills-${SOURCE_COMMIT}/" "$SOURCE_COMMIT" \
    | gzip -n > "$output/source.tar.gz"
fi
for run in first second; do
  mkdir -- "$output/$run"
  python3 - "$builder" "$output/source.tar.gz" "$SOURCE_SHA256" \
    "$SOURCE_COMMIT" "$BASE_VERSION" "$RELEASE_VERSION" "$output/$run" <<'PYTHON'
import json
import pathlib
import runpy
import sys

builder, source, expected, revision, base, release, destination = sys.argv[1:]
build = runpy.run_path(builder)["build"]
outputs, report = build(pathlib.Path(source).read_bytes(), expected, revision, base, release)
root = pathlib.Path(destination)
for name, data in outputs.items():
    with (root / name).open("xb") as stream:
        stream.write(data)
with (root / "report.json").open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(report, stream, ensure_ascii=False, sort_keys=True, indent=2)
    stream.write("\n")
PYTHON
 done
for format in agent-plugins claude; do
  name="${plugin_name}-${RELEASE_VERSION}-${format}.zip"
  cmp -- "$output/first/$name" "$output/second/$name"
done
cmp -- "$output/first/report.json" "$output/second/report.json"
(cd -- "$output" && sha256sum source.tar.gz first/*.zip > SHA256SUMS)
(cd -- "$output" && sha256sum --check SHA256SUMS)
```

Each run starts a separate Python process from the same copied or generated input and checks it against the externally supplied `SOURCE_SHA256`. Require both to succeed and their ZIPs and reports to match byte for byte. The builder's own repeated encoding check is additional evidence, not the second build. A hash mismatch or any validation failure stops this candidate; resolve the input or projection issue before rebuilding.

## Prepare a test snapshot

For a test build, use the intended release's numeric core with `-0.snapshot.<N>` before its lineage. A version with no lineage uses `<core>-0.snapshot.<N>`. With one upstream baseline it uses `<core>-0.snapshot.<N>+from.<upstream>`. An [Unleashed] version based on a [Leashed] parent uses `<core>-0.snapshot.<N>+from.rsl.<Leashed-core>.from.<upstream>`. `N` is a positive integer with no leading zero. Use the requested sequence and the issued-version history for the edition from the maintained private issuance record, including withdrawn versions. A newly issued snapshot sorts above the preceding release and earlier snapshots of its edition and target, and below its intended release. Lineage has no effect on precedence.

Use the reviewed builder and the same hash-bound tar and tool evidence as for a release. The source manifests and package metadata must agree on their existing version. The builder stamps the requested snapshot identity into both ZIP formats and records the original source version in provenance.

Use a trusted, full checkout of the fork with exclusive custody of its Git state. Set `SOURCE_CHECKOUT` to that checkout and `RELEASE_LINE_OBSERVATION` to a new JSON file in the preparation tree. From the reviewed builder checkout, collect the observation once for the pinned `SOURCE_COMMIT`:

```sh
python3 - "$SOURCE_CHECKOUT" "$SOURCE_COMMIT" "$RELEASE_LINE_OBSERVATION" <<'PYTHON'
import json
import pathlib
import runpy
import sys

checkout, revision, destination = sys.argv[1:]
builder = runpy.run_path("scripts/build-release-archives.py")
observation = builder["observe_release_line"](checkout, revision)
with pathlib.Path(destination).open("x", encoding="utf-8") as stream:
    json.dump(observation, stream, indent=2)
    stream.write("\n")
print(builder["describe_release_line"](observation, revision)["standing"])
PYTHON
```

The builder fetches canonical `main`, checks that the fetched commit matches `origin/main`, and runs `git merge-base --is-ancestor` against that fixed commit. A result of 0 establishes that the source is on the release line. A result of 1 establishes that it is off the line. A failed fetch, shallow checkout, noncanonical origin, unavailable fetched tip, or any other ancestry result leaves standing unestablished. Establish standing before deciding whether the source can be exposed.

For source off the line, set `LANDING_OR_WITHDRAWAL_ISSUE` to the applicable Real Skills Issue URL. Set `RETAINED_REF` to `refs/heads/retained/delivered/<identifier>`, where `<identifier>` is the edition prefix `rsl-` or `rsu-` followed by the snapshot version. Set `RETAINED_SOURCE_EVIDENCE` to a new JSON file in the preparation tree. Capture the exact requested ref and GitHub rules together before any separately authorized push:

```sh
python3 - "$RETAINED_REF" "$LANDING_OR_WITHDRAWAL_ISSUE" "$RETAINED_SOURCE_EVIDENCE" <<'PYTHON'
import json
import pathlib
import subprocess
import sys
from urllib.parse import quote

ref, issue, destination = sys.argv[1:]
prefix = "refs/heads/retained/delivered/"
identifier = ref.removeprefix(prefix)
if identifier == ref or not identifier or "/" in identifier:
    raise SystemExit("expected one delivered snapshot ref")
branch = quote(ref.removeprefix("refs/heads/"), safe="")
rules = subprocess.check_output(
    ["gh", "api", "--hostname", "github.com", "--method", "GET",
     f"repos/nisavid/real-skills/rules/branches/{branch}"],
    text=True,
)
evidence = {"ref": ref, "landing_or_withdrawal_issue": issue, "github_rules": json.loads(rules)}
with pathlib.Path(destination).open("x", encoding="utf-8") as stream:
    json.dump(evidence, stream, indent=2)
    stream.write("\n")
PYTHON
```

Use the resulting observation file as written. Confirm the applicable repository ruleset has no bypass actors and restricts updates, deletion, and force pushes. Keep the rules read before the push as evidence. [Protected-place decision](https://github.com/nisavid/real-skills/issues/133)

Set `SNAPSHOT_INPUT` to the path of a JSON file containing these inputs:

- `issued_versions` maps each plugin name to its list of issued snapshot versions from the maintained private issuance record.
- `previous_release` is the exact recorded package version of the edition's greatest previously exposed named release by numeric core. Use the release and account records described in [Build a named release](#build-a-named-release). Include withdrawn named releases. Exclude unexposed drafts, snapshots, and test builds exposed under mistaken named versions. Use `null` only when the records establish that the edition has no previously exposed named release. Stop if the records are unavailable or leave the inventory or greatest version uncertain.
- `channels` lists intended delivery kinds using `native-codex`, `native-claude-code`, `private-chatgpt`, `private-claude`, or `local-artifact-store`.
- `source_review` identifies the source review evidence using [the shared guidance](https://github.com/nisavid/provingkit/issues/1142), or is `null` when there is no review.

Set `SOURCE_TAR` to the fixed gzip tar and `SNAPSHOT_VERSION` to the requested version. Set `SNAPSHOT_BUILD_DIR` to a new directory inside the preparation tree. Pass the collected `RETAINED_SOURCE_EVIDENCE` file for source off the line. Leave that variable unset for other source. Invoke the snapshot entry point from the reviewed builder checkout:

```sh
python3 - "$SOURCE_TAR" "$SOURCE_SHA256" "$SOURCE_COMMIT" "$BASE_VERSION" "$SNAPSHOT_VERSION" \
    "$SNAPSHOT_INPUT" "$RELEASE_LINE_OBSERVATION" "${RETAINED_SOURCE_EVIDENCE:-}" \
    "$SNAPSHOT_BUILD_DIR" <<'PYTHON'
import json
import pathlib
import runpy
import sys

source, digest, revision, base, version, inputs, observation, retained, destination = sys.argv[1:]
builder = runpy.run_path("scripts/build-release-archives.py")
options = json.loads(pathlib.Path(inputs).read_text(encoding="utf-8"))
release_line = json.loads(pathlib.Path(observation).read_text(encoding="utf-8"))
retained_source = json.loads(pathlib.Path(retained).read_text(encoding="utf-8")) if retained else None
archives, report = builder["build_snapshot"](
    pathlib.Path(source).read_bytes(), digest, revision, base, version, release_line=release_line,
    retained_source=retained_source, **options,
)
root = pathlib.Path(destination)
root.mkdir()
for name, content in archives.items():
    with (root / name).open("xb") as stream:
        stream.write(content)
with (root / "report.json").open("x", encoding="utf-8") as stream:
    json.dump(report, stream, ensure_ascii=False, sort_keys=True, indent=2)
    stream.write("\n")
PYTHON
```

Verify the two ZIPs and `snapshot_record` in the report inside the preparation tree. Repeat the build with the same observation and inputs in a separate output directory and compare the archives byte for byte.

### Before the first copy

Require established release-line standing. For source off the line, keep the landing or withdrawal Issue, the exact kept ref, and GitHub's rules read before push.

1. Confirm the home of the maintained private issuance record and that it is available. Stop before first exposure if its home is unconfirmed or the record is unavailable. Take exclusive custody for the plugin name and the intended release's numeric major, minor, and patch. Resolve any pending first transfer for that key before reading issuance history. If the recorded bytes are confirmed exposed, record the binding as issued. Record a failed transfer only if no first exposure occurred and the transfer can no longer expose the bytes. Preserve the original binding in either case. If neither outcome is established, leave the transfer pending and stop. The pending record keeps this hold across sessions.
2. Reread issuance history for that key and compare sequences across all lineage spellings. Refuse first exposure if the draft no longer advances the last issued snapshot or would bind a previously recorded identity to different source or bytes. Reread the release and account records using the same scope and stop conditions as for `previous_release`. Refuse first exposure if any included named release has a numeric core at or above the intended release's. Recompute `previous_release` from the reread, using `null` only when the scoped records establish that the edition has no previously exposed named release, and require an exact match with the draft. If custody lapses or becomes uncertain, restart at step 1 and repeat the checks before transferring. Any retry of a confirmed failed first transfer must use the original binding and pass the current first-exposure checks.
3. For source off the line, confirm from a current read that [Issue #133 records protection](https://github.com/nisavid/real-skills/issues/133). Read the effective GitHub rules for the exact kept ref and the applicable repository ruleset. Confirm that updates, deletion, and force pushes are still restricted and that the ruleset has no bypass actors. Read the canonical remote and verify that the exact ref points to the packaged source commit. Stop unless all these checks pass. Repeat all of these reads if there is a wait before the first transfer. After loss of custody, restart at step 1.
4. With custody held, repeat step 2's release and account record read and both named-release checks after completing step 3 if it applies, and after any wait. Pass those checks immediately before marking the first transfer pending. Persist the full snapshot and intended release identifiers, including lineage, with the source revision, both ZIP digests, channel kinds, source review status, standing, and retained-source evidence where applicable. Mark the first transfer pending before any bytes leave the build tree, including a copy to a local store or cache. Keep custody through the handoff and resolve its outcome using step 1. If a wait interrupts the handoff after the pending mark, return to step 1 before attempting a transfer. If no bytes have left the build tree, end that attempt first. Step 1 then records it as failed and keeps its binding. Preserve the pending status if a session ends or the transfer's effect is uncertain. Coordination with named-release publication from the final record read through resolution of the first transfer belongs to [the release pipeline](https://github.com/nisavid/real-skills/issues/56).

An already exposed snapshot may be redelivered with its recorded identity, source, and bytes without moving the last issued position. A snapshot with no source review goes only to its recorded channels.

Each installation needs Ivan's separate authorization. State the source review status in the request, including when there is no source review. Branch pushes and consumer qualification follow their own procedures.

## Verify against Git

Compare the ZIPs directly with the source commit, independently of the builder's report and tar reader. Read the commit's manifests and blobs with Git object commands, such as `git ls-tree -r -z` and `git cat-file blob`. Derive the selected inventory from that tree and require agreement between the Claude manifest, the native manifest, and every promoted skill root. Account for every selected file, including supporting files, and for `LICENSE`. Reject selected links, special entries, nested skills, duplicate destination names, and unexpected archive members. Git archive attributes can omit or substitute content; a successful tar build does not replace this comparison.

Require ZIP member bytes and Unix modes to match the Git blobs: Git mode `100644` maps to `0644`, and `100755` maps to `0755`. Both ZIPs contain the source `LICENSE` bytes and mode. If the manifest specifies an icon, require the path to resolve inside each archive and its bytes and mode to match the source commit. When an icon is declared, both ZIPs also contain the artwork credit `assets/ICON-CREDITS.md`. The credit is required unless the declared icon is the historic Wayfinder icon `./assets/wayfinder.svg` and no placement sidecar is present; then the ZIPs include the credit only when the source has it. When `assets/icon-placements.json` selects a composer icon, verify that its path matches the native manifest and that its bytes and mode match the source in the Agent Plugins ZIP. Verify every artwork and credit entry in the source mapping and digest report. For a historic Wayfinder release that declares `assets/wayfinder.svg`, check the derivation with the reviewed `scripts/build-wayfinder-icon.py` using both `assets/wayfinder-source.svg` and `assets/wayfinder.svg` read directly from `SOURCE_COMMIT`, rather than the procedure checkout. Place that reviewed checker and the two Git blobs in the same relative paths in an isolated directory, run the checker with `--check`, and record the checker revision, source commit, and SHA-256 of both blobs. Every selected `SKILL.md` and `agents/openai.yaml` remains byte-identical, with paired user-invocation controls. Use the selected source name as `<plugin-name>` in the following complete layouts:

- `<plugin-name>-<release>-agent-plugins.zip`: root `plugin.json`, `LICENSE`, and `RELEASE.json`, plus, when an icon is declared, the listing icon, the artwork credit (required except for the historic Wayfinder icon without a placement sidecar), and the composer icon a placement sidecar selects; each complete selected tree maps from `skills/<bucket>/<name>/` to `skills/<name>/`.
- `<plugin-name>-<release>-claude.zip`: `.claude-plugin/plugin.json`, `LICENSE`, and `RELEASE.json`, plus, when an icon is declared, the listing icon and the artwork credit (required except for the historic Wayfinder icon without a placement sidecar); each complete selected tree retains `skills/<bucket>/<name>/`.

For each Real Skills [Leashed] archive whose source selects Windflower, require that selected icon. For each archive that declares an icon, perform and record the light- and dark-background appearance check in the native package procedure, identifying the source revision, archive format, and observed surface or preview method. Record provider rendering as unobserved when no authorized provider observation is available; an archive or local preview alone does not establish it.

Generated manifest and provenance files have mode `0644`. Compare the generated manifests with their source JSON. Expect the builder's fixed fork repository URL and the selected source name. For a release, the version must match the source. For a snapshot, both archive manifests must carry the requested snapshot version while `RELEASE.json` retains the original source version. The portable manifest omits Claude's `skills`, adds the schema URL, and copies the native `interface` into `extensions.com.openai.interface`. The Claude manifest copies `displayName` from the native interface. Other Claude fields remain as the builder defines. Verify `RELEASE.json` identifies the source commit, source hash, fork source version, upstream base and artifact versions, format, manifest transform, and complete selected-file mapping with hashes and modes. Verify its license hash. Use the direct Git comparison to establish content preservation.

## Evidence and gates

Retain the source commit and tar hash, reviewed procedure revision and builder hash, dependency versions, both independent build results, direct Git comparison, reports, and verified checksums. The link scanner checks only its supported inline Markdown links outside recognized fenced blocks, and only relative file or directory existence. It does not establish complete Markdown-link coverage, fragment validity, external URL reachability, or general security. Review relocation-sensitive links beyond that coverage when the selected inputs need it. Package checks establish neither license clearance beyond preserving the source license nor harness behavior.

Before publication, complete the native procedure's applicable source checks and the repository's independent review on the final procedure and candidate inputs. Record review evidence for the release artifacts and rerun affected checks whenever inputs, builder bytes, or relevant dependencies change. Before claiming discovery or qualifying an installation, exercise discovery for the selected ZIP through its intended harness route: compare observed names with the promoted inventory, confirm non-promoted names are absent, and record harness versions and observed invocation controls. Before qualifying an edition for a harness, compare the edition's skill names with that harness's built-in names, and record the result under [Harness built-in names](#harness-built-in-names). Source metadata alone does not establish runtime enforcement. Unavailable or failed required review or direct verification blocks the affected release. Unavailable or failed discovery blocks the corresponding consumer qualification.

Follow the standing Git publication workflow for authorized repository changes. Release upload or publication, final installation, host configuration changes, and official-directory submission each retain their own authorization and acceptance requirements. Archive construction and discovery do not complete those actions. Consumers load the reviewed procedure revision and verify its required evidence before dependent use; useful corrections return to this maintained procedure and its builder.

## Harness built-in names

A harness built-in that shares a skill's bare name can take that name, so a bare call can reach the built-in instead of this collection's skill. Record each comparison here with the harness, the shared names, and the source. Only a reservation observed on a supported harness and recorded here makes a sibling call to that name plugin-qualified. A name that was reported but not observed is a lead to check, and sibling calls to it keep the bare name until the reservation is observed. Every other sibling call keeps its bare name.

On 2026-12-28 (UTC), the 28 skill names of a Real Skills [Unleashed] snapshot (`1.3.5-0.snapshot.1+from.1.3.2`) were compared with the command names that Claude Code 2.1.358 listed and the skill names that Codex CLI 0.180.0 listed, each before the snapshot was installed ([source](https://github.com/nisavid/real-skills/issues/200#issuecomment-8234388107)). The bullets below call this the snapshot comparison. The `leashed` branch has the same 28 skill names, so its results apply to [Leashed] 1.3.5 too. The published 1.3.4 has 27: it lacks `probing`.

Known so far:

- **Claude Code:** `code-review`. Observed on 2026-11-18: with every other provider removed, the profile listed the built-in under the bare name beside the plugin's qualified skill. In the snapshot comparison, it was the only shared name that Claude Code listed.
- **Claude Code:** `prototype`, from an upstream report of a hidden built-in ([mattpocock/skills#1019](https://github.com/mattpocock/skills/issues/1019)). Not listed in the snapshot comparison. A listing may not show a hidden built-in, so the name stays a lead.
- **Claude Code:** `pr`, present in the 2.1.327 bundled-skill list (static inspection). Not listed in the snapshot comparison, but a listing may not show every built-in, so the name stays a lead.
- **Claude Code, standalone copy** (not a supported install route): whether the bare `code-review` reaches the copy or the built-in has not been checked.
- **Copilot CLI:** `research`, from an upstream report ([mattpocock/skills#857](https://github.com/mattpocock/skills/issues/857)). This fork has not observed it.
- **ChatGPT upload route** ([the install block](../../.agents/install-block.md)): not checked. Whether it reserves any of these names, or resolves a plugin-qualified skill name, has not been observed.
- **Codex:** no shared name in the snapshot comparison. That was an install check with no model run, so whether Codex reserves a name it does not list, or resolves a plugin-qualified skill name, has not been observed.

## Check provenance in CI

Use this job for named releases. Its verifier refuses snapshot versions.

The provenance job supports `real-skills-leashed` and `real-skills-unleashed`. Run **Release archive provenance** manually on the default branch for one reviewed, repository-reachable release source. Supply its full commit ID, independently retained source-tar SHA-256, the verified upstream release commit and base version, and the already allocated release version. Verify upstream tag resolution and account for the fork changes before dispatch. The job checks ancestry and version consistency using those inputs. The job has read-only repository access and requires no provider credentials. It runs one candidate at a time on Linux with a ten-minute timeout.

For a local run from a reviewed checkout, use a Python interpreter with PyYAML installed. Use that interpreter for preflight and the provenance command. Make the pinned builder commit available in the selected Git object database. Obtain its full commit ID with `python scripts/check-release-archive-provenance.py --builder-revision`. If the object is absent, fetch that exact commit from the fork's trusted GitHub origin. The runner verifies the builder and procedure digests before executing the builder. To check changes to the automation, complete that preflight, install pytest in the same interpreter, and run `python -m pytest -q tests/release_archive`. A failed suite blocks the changed automation. For a local provenance run, use the same release inputs:

```sh
python scripts/check-release-archive-provenance.py build \
  --repo . --source "$SOURCE_COMMIT" --source-sha256 "$SOURCE_SHA256" \
  --upstream "$UPSTREAM_COMMIT" --base "$BASE_VERSION" \
  --release "$RELEASE_VERSION" --output "$OUTPUT_DIR"
```

The runner generates its source tar with the historical `mattpocock-skills-<full SHA>/` root. Its pinned builder accepts either root, but source hashes recorded for this runner depend on the historical one. For this runner, identify and hash the source tar using that root; the manual build block above generates a different prefix when no `SOURCE_TAR` is supplied. Updating this manual builder does not update the runner's pinned builder or hashes.

The runner executes the pinned archive builder in two separate Python processes. Its independent verifier derives both expected ZIPs' contents from the source Git tree. It checks the complete layouts, selected bytes and modes, generated manifests, provenance, and declared icon bytes. It checks Wayfinder asset derivation when the source declares the Wayfinder SVG. To check one existing ZIP against the same source binding, use the `verify` subcommand with `--format agent-plugins` or `--format claude` and `--archive PATH` in place of `--output`.

Use a new output directory per attempt. Keep the receipt with the reviewed pilot checkout commit for a local run, or the workflow run URL and its head commit for a hosted run. Match the receipt’s runner and verifier hashes to the corresponding Git blobs in that commit. The receipt fields `procedure_revision` and `procedure_sha256` identify the separately pinned builder procedure. The receipt also binds the source, toolchain, builder, archive digests, and cleanup. A nonzero exit or missing receipt leaves the run failed or incomplete. Check the logs and reconcile the original attempt before issuing another. The hosted runner disposes of its workspace after the job. The job qualifies archive repeatability and Git correspondence. Appearance checks, provider rendering, discovery, installation, and invocation require their own evidence.

For a hosted replay before merge, create the dedicated `nisavid/archive-provenance-replay` branch once at the reviewed workflow commit. Branch creation exercises the push entry with the fixed historical Leashed source, which predates the Wayfinder icon. Subsequent pushes skip the job. A passing replay supplies evidence for that exact historical source and push entry. Observe a default-branch manual dispatch separately before claiming it works. When a Leashed source selects Wayfinder, verify that icon and its appearance; when it selects Windflower, perform the Windflower checks above. The manual release can proceed under its applicable checks independently of the provenance job.
