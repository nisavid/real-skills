import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { chmodSync, existsSync, mkdtempSync, mkdirSync, readFileSync, readdirSync, readlinkSync, lstatSync, rmSync, writeFileSync, copyFileSync, symlinkSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "node:test";

const repo = join(dirname(fileURLToPath(import.meta.url)), "..");

const catalogPaths = [".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"];
const [leashedPin, unleashedPin, otherPin] = ["1", "2", "3"].map((digit) => digit.repeat(40));

function pinnedEntry(name, sha) {
  return { name, source: { source: "url", url: "https://github.com/nisavid/real-skills", sha } };
}

function pinnedCatalog(...plugins) {
  return { name: "real-skills", plugins: plugins.length ? plugins : [pinnedEntry("real-skills-leashed", leashedPin)] };
}

function putCatalogs(f, claude, codex = claude) {
  for (const [index, catalog] of [claude, codex].entries()) f.put(catalogPaths[index], JSON.stringify(catalog));
}

function fixture(t, name = "real-skills-leashed") {
  const root = mkdtempSync(join(tmpdir(), "plugin-package-test-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const put = (path, bytes) => {
    mkdirSync(dirname(join(root, path)), { recursive: true });
    writeFileSync(join(root, path), bytes);
  };
  const manifest = {
    name, version: "1.3.1", author: { name: "Matt Pocock" },
    license: "MIT", skills: ["./skills/engineering/tdd", "./skills/productivity/handoff"],
  };
  put("package.json", JSON.stringify({ version: "1.3.1" }));
  put(".claude-plugin/plugin.json", JSON.stringify(manifest, null, 2) + "\n");
  put("LICENSE", "MIT attribution fixture\n");
  putCatalogs({ put }, pinnedCatalog());
  put("skills/engineering/tdd/SKILL.md", "---\nname: tdd\n---\n# TDD\n");
  put("skills/engineering/tdd/agents/openai.yaml", "policy:\n  allow_implicit_invocation: false\n");
  put("skills/engineering/tdd/references/binary.bin", Buffer.from([0, 255, 13, 10]));
  put("skills/productivity/handoff/SKILL.md", "---\nname: handoff\ndisable-model-invocation: true\n---\n# Handoff\n");
  put("skills/productivity/handoff/agents/openai.yaml", "policy:\n  allow_implicit_invocation: false\n");
  put("skills/misc/secret-draft/SKILL.md", "Excluded draft\n");
  mkdirSync(join(root, "scripts"), { recursive: true });
  copyFileSync(join(repo, "scripts/build-plugin-package.mjs"), join(root, "scripts/build-plugin-package.mjs"));
  const run = (...args) => spawnSync(process.execPath, [join(root, "scripts/build-plugin-package.mjs"), ...args], { encoding: "utf8" });
  return { root, put, run, manifest };
}

test("build selects original promoted directories from the repository root without copying or changing source bytes", (t) => {
  const f = fixture(t);
  const sources = snapshot(join(f.root, "skills"));
  const claude = readFileSync(join(f.root, ".claude-plugin/plugin.json"));
  const license = readFileSync(join(f.root, "LICENSE"));
  const result = f.run();
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(snapshot(join(f.root, "skills")), sources);
  assert.deepEqual(readFileSync(join(f.root, ".claude-plugin/plugin.json")), claude);
  assert.deepEqual(readFileSync(join(f.root, "LICENSE")), license);
  assert.throws(() => lstatSync(join(f.root, "plugins/real-skills-leashed")), { code: "ENOENT" });
  const codex = JSON.parse(readFileSync(join(f.root, ".codex-plugin/plugin.json")));
  assert.deepEqual(codex.skills, f.manifest.skills);
  assert.equal(codex.name, "real-skills-leashed");
  assert.equal(codex.version, "1.3.1");
  assert.equal(codex.interface.displayName, "Real Skills [Leashed]");
  assert.equal(codex.interface.developerName, "Ivan D Vasin");
  assert.equal(readFileSync(join(f.root, "skills/misc/secret-draft/SKILL.md"), "utf8"), "Excluded draft\n");
});

test("build emits a separately named Unleashed package and preserves the selected skill files", (t) => {
  const f = fixture(t, "real-skills-unleashed");
  f.put("package.json", JSON.stringify({ name: "real-skills-unleashed", version: "1.3.1" }));
  f.put("skills/engineering/tdd/agents/openai.yaml", "{}\n");
  f.put("skills/productivity/handoff/SKILL.md", "---\nname: handoff\n---\n# Handoff\n");
  f.put("skills/productivity/handoff/agents/openai.yaml", "{}\n");
  const source = snapshot(join(f.root, "skills"));

  const result = f.run();
  assert.equal(result.status, 0, result.stderr);
  const manifest = JSON.parse(readFileSync(join(f.root, ".codex-plugin/plugin.json")));
  assert.equal(manifest.name, "real-skills-unleashed");
  assert.equal(manifest.interface.displayName, "Real Skills [Unleashed]");
  assert.deepEqual(manifest.skills, ["./skills/engineering/tdd", "./skills/productivity/handoff"]);
  assert.deepEqual(snapshot(join(f.root, "skills")), source);
  assert.equal(f.run("--check").status, 0);
});

test("build and check reject a conflicting package identity before writing", (t) => {
  const f = fixture(t, "real-skills-unleashed");
  f.put("package.json", JSON.stringify({ name: "real-skills-unleashed", version: "1.3.1" }));
  assert.equal(f.run().status, 0);
  f.manifest.description = "changed manifest content";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  f.put("package.json", JSON.stringify({ name: "real-skills-leashed", version: "1.3.1" }));
  const before = snapshot(f.root);

  for (const args of [[], ["--check"]]) {
    const result = f.run(...args);
    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /Source plugin identity or version does not match package.json/);
    assert.deepEqual(snapshot(f.root), before);
  }
});

function snapshot(root) {
  const entries = {};
  function visit(path) {
    const stat = lstatSync(join(root, path));
    entries[path] = { mtime: stat.mtimeMs, mode: stat.mode, bytes: stat.isFile() ? readFileSync(join(root, path)) : null, link: stat.isSymbolicLink() ? readlinkSync(join(root, path)) : null };
    if (stat.isDirectory()) for (const name of readdirSync(join(root, path)).sort()) visit(path ? `${path}/${name}` : name);
  }
  visit("");
  return entries;
}

test("check detects native manifest drift without writing and rebuild repairs only that manifest", (t) => {
  const f = fixture(t);
  assert.equal(f.run().status, 0);
  const sources = snapshot(join(f.root, "skills"));
  const current = snapshot(f.root);
  assert.equal(f.run("--check").status, 0);
  assert.deepEqual(snapshot(f.root), current);
  f.put(".codex-plugin/plugin.json", '{"skills":"./skills"}');
  const changed = snapshot(f.root);
  assert.notEqual(f.run("--check").status, 0);
  assert.deepEqual(snapshot(f.root), changed);
  assert.equal(f.run().status, 0);
  assert.deepEqual(snapshot(join(f.root, "skills")), sources);
  assert.equal(f.run("--check").status, 0);
});

test("successful regeneration preserves the existing native manifest mode and updates its content", (t) => {
  const f = fixture(t);
  assert.equal(f.run().status, 0);
  const destination = join(f.root, ".codex-plugin/plugin.json");
  const before = readFileSync(destination);
  chmodSync(destination, 0o640);
  f.manifest.description = "updated metadata with preserved permissions";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  const result = f.run();
  assert.equal(result.status, 0, result.stderr);
  assert.equal(lstatSync(destination).mode & 0o7777, 0o640);
  const after = readFileSync(destination);
  assert.notDeepEqual(after, before);
  assert.equal(JSON.parse(after).description, f.manifest.description);
});

test("failed output write preserves the existing native manifest", (t) => {
  if (process.platform !== "linux") return t.skip("requires Linux file-size limit");
  const f = fixture(t);
  assert.equal(f.run().status, 0);
  const destination = join(f.root, ".codex-plugin/plugin.json");
  const before = readFileSync(destination);
  f.manifest.description = "x".repeat(8192);
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  const result = spawnSync("bash", ["-c", 'trap "" XFSZ; ulimit -f 1; exec "$@"', "limited-build", process.execPath, join(f.root, "scripts/build-plugin-package.mjs")], { encoding: "utf8" });
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /EFBIG/);
  assert.deepEqual(readFileSync(destination), before);
  assert.deepEqual(readdirSync(join(f.root, ".codex-plugin")), ["plugin.json"]);
});

test("failed replacement preserves the existing native manifest", (t) => {
  const f = fixture(t);
  assert.equal(f.run().status, 0);
  const destination = join(f.root, ".codex-plugin/plugin.json");
  const before = readFileSync(destination);
  f.manifest.description = "updated metadata";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  f.put("fail-rename.cjs", `const fs = require("node:fs");
fs.renameSync = () => { const error = new Error("injected replacement failure"); error.code = "EIO"; throw error; };
require("node:module").syncBuiltinESMExports();
`);
  const result = spawnSync(process.execPath, ["--require", join(f.root, "fail-rename.cjs"), join(f.root, "scripts/build-plugin-package.mjs")], { encoding: "utf8" });
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /injected replacement failure/);
  assert.deepEqual(readFileSync(destination), before);
  assert.deepEqual(readdirSync(join(f.root, ".codex-plugin")), ["plugin.json"]);
});

test("failed generation leaves no partial manifest when the destination is absent", async (t) => {
  await t.test("replacement fails", (t) => {
    const f = fixture(t);
    f.put("fail-rename.cjs", `const fs = require("node:fs");
fs.renameSync = () => { throw new Error("injected replacement failure"); };
require("node:module").syncBuiltinESMExports();
`);
    const result = spawnSync(process.execPath, ["--require", join(f.root, "fail-rename.cjs"), join(f.root, "scripts/build-plugin-package.mjs")], { encoding: "utf8" });
    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /injected replacement failure/);
    assert.throws(() => lstatSync(join(f.root, ".codex-plugin/plugin.json")), { code: "ENOENT" });
    assert.deepEqual(readdirSync(join(f.root, ".codex-plugin")), []);
  });
  await t.test("write fails", (t) => {
    if (process.platform !== "linux") return t.skip("requires Linux file-size limit");
    const f = fixture(t);
    f.manifest.description = "x".repeat(8192);
    f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
    const result = spawnSync("bash", ["-c", 'trap "" XFSZ; ulimit -f 1; exec "$@"', "limited-build", process.execPath, join(f.root, "scripts/build-plugin-package.mjs")], { encoding: "utf8" });
    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /EFBIG/);
    assert.throws(() => lstatSync(join(f.root, ".codex-plugin/plugin.json")), { code: "ENOENT" });
    assert.deepEqual(readdirSync(join(f.root, ".codex-plugin")), []);
  });
});

test("invalid promoted inventory is rejected before changing the native manifest", async (t) => {
  const cases = {
    "omitted promoted skill": (f) => f.manifest.skills.pop(),
    "unlisted promoted skill": (f) => f.put("skills/engineering/new-skill/SKILL.md", "new\n"),
    "duplicate path": (f) => f.manifest.skills.push(f.manifest.skills[0]),
    "non-promoted path": (f) => f.manifest.skills.push("./skills/misc/secret-draft"),
    "path escape": (f) => f.manifest.skills.push("./skills/engineering/../../outside"),
    "missing skill entry": (f) => rmSync(join(f.root, "skills/engineering/tdd/SKILL.md")),
    "ambiguous skill name": (f) => { f.put("skills/productivity/tdd/SKILL.md", "duplicate\n"); f.manifest.skills.push("./skills/productivity/tdd"); },
    "version mismatch": (f) => f.put("package.json", JSON.stringify({ version: "9.9.9" })),
  };
  for (const [name, change] of Object.entries(cases)) await t.test(name, (t) => {
    const f = fixture(t);
    assert.equal(f.run().status, 0);
    change(f);
    f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
    const before = snapshot(f.root);
    for (const args of [[], ["--check"]]) {
      assert.notEqual(f.run(...args).status, 0);
      assert.deepEqual(snapshot(f.root), before);
    }
  });
});

test("check reports an absent native manifest without creating it and rejects unknown options", (t) => {
  const f = fixture(t);
  const before = snapshot(f.root);
  assert.notEqual(f.run("--check").status, 0);
  assert.deepEqual(snapshot(f.root), before);
  assert.notEqual(f.run("--chekc").status, 0);
  assert.deepEqual(snapshot(f.root), before);
});

test("build preserves executable source bits and unrelated repository contents", (t) => {
  const f = fixture(t);
  f.put("plugins/other-package/sentinel", "unrelated package\n");
  f.put("skills/engineering/tdd/scripts/check.sh", "#!/bin/sh\nexit 0\n");
  chmodSync(join(f.root, "skills/engineering/tdd/scripts/check.sh"), 0o755);
  const source = snapshot(join(f.root, "skills"));
  const unrelated = snapshot(join(f.root, "plugins"));
  assert.equal(f.run().status, 0);
  assert.deepEqual(snapshot(join(f.root, "skills")), source);
  assert.deepEqual(snapshot(join(f.root, "plugins")), unrelated);
  assert.equal(f.run("--check").status, 0);
});

test("build and check refuse catalogs that select a directory or rename the plugin, without writes", async (t) => {
  const [claude, codex] = catalogPaths;
  const select = (f, path, source) => f.put(path, JSON.stringify(pinnedCatalog({ name: "real-skills-leashed", source })));
  const refused = (path) => new RegExp(`Marketplace must pin each edition .*: ${path.replaceAll(".", "\\.")}\\n`);
  const cases = {
    "Claude repository root": [refused(claude), (f) => select(f, claude, "./")],
    "Codex repository root": [refused(codex), (f) => select(f, codex, { source: "local", path: "./" })],
    "repository root in both catalogs": [refused(claude), (f) => { select(f, claude, "./"); select(f, codex, { source: "local", path: "./" }); }],
    "Claude copied-tree routing": [refused(claude), (f) => select(f, claude, "./plugins/real-skills-leashed")],
    "Codex copied-tree routing": [refused(codex), (f) => select(f, codex, { source: "local", path: "./plugins/real-skills-leashed" })],
    "changed plugin identity": [refused(codex), (f) => f.put(codex, JSON.stringify(pinnedCatalog(pinnedEntry("renamed", leashedPin))))],
    "portable discovery override": [/Root plugin\.json would override native discovery/, (f) => f.put("plugin.json", JSON.stringify({ name: "real-skills-leashed" }))],
  };
  for (const [name, [message, change]] of Object.entries(cases)) await t.test(name, (t) => assertRejected(t, message, change));
});

test("build and check accept catalogs that pin one or more editions to full commit IDs", async (t) => {
  const leashed = pinnedEntry("real-skills-leashed", leashedPin);
  const unleashed = pinnedEntry("real-skills-unleashed", unleashedPin);
  const cases = {
    "only Leashed": [pinnedCatalog(leashed)],
    "only Unleashed": [pinnedCatalog(unleashed)],
    "both editions": [pinnedCatalog(leashed, unleashed)],
    "both editions in a different order per catalog": [pinnedCatalog(leashed, unleashed), pinnedCatalog(unleashed, leashed)],
  };
  for (const edition of ["real-skills-leashed", "real-skills-unleashed"]) {
    for (const [name, catalogs] of Object.entries(cases)) await t.test(`${edition} package, ${name}`, (t) => {
      const f = fixture(t, edition);
      f.put("package.json", JSON.stringify({ name: edition, version: "1.3.1" }));
      putCatalogs(f, ...catalogs);
      for (const args of [[], ["--check"]]) {
        const result = f.run(...args);
        assert.equal(result.status, 0, result.stderr);
      }
      assert.equal(JSON.parse(readFileSync(join(f.root, ".codex-plugin/plugin.json"))).name, edition);
    });
  }
});

test("build and check reject catalog pins that are not one full commit ID, without writes", async (t) => {
  const url = "https://github.com/nisavid/real-skills";
  const sources = {
    "branch as ref": { source: "url", url, ref: "main" },
    "release tag as ref": { source: "url", url, ref: "refs/tags/v1.3.4+from.1.3.2" },
    "commit ID as ref": { source: "url", url, ref: leashedPin },
    "commit ID beside a ref": { source: "url", url, ref: "main", sha: leashedPin },
    "no selector": { source: "url", url },
    "branch name as sha": { source: "url", url, sha: "main" },
    "abbreviated sha": { source: "url", url, sha: leashedPin.slice(0, 7) },
    "uppercase sha": { source: "url", url, sha: "A".repeat(40) },
    "sha with a trailing newline": { source: "url", url, sha: `${leashedPin}\n` },
    "sha in an array": { source: "url", url, sha: [leashedPin] },
    "null sha": { source: "url", url, sha: null },
  };
  for (const [name, source] of Object.entries(sources)) await t.test(name, (t) => {
    const catalog = pinnedCatalog({ name: "real-skills-leashed", source });
    assertRejected(t, /Marketplace must pin each edition/, (f) => putCatalogs(f, catalog));
  });
});

test("build and check reject invalid or disagreeing pinned catalogs, without writes", async (t) => {
  const leashed = pinnedEntry("real-skills-leashed", leashedPin);
  const unleashed = pinnedEntry("real-skills-unleashed", unleashedPin);
  const moving = { ...unleashed, source: { source: "url", url: unleashed.source.url, ref: "main" } };
  const invalid = /Marketplace must pin each edition/;
  const disagree = /Marketplace catalogs disagree/;
  const cases = {
    "no entries": [invalid, { name: "real-skills", plugins: [] }],
    "entries that are not a list": [invalid, { name: "real-skills", plugins: {} }],
    "null entry": [invalid, pinnedCatalog(null)],
    "different marketplace name": [invalid, { ...pinnedCatalog(), name: "other-marketplace" }],
    "unknown edition": [invalid, pinnedCatalog(leashed, pinnedEntry("real-skills-other", unleashedPin))],
    "repeated edition": [invalid, pinnedCatalog(leashed, pinnedEntry("real-skills-leashed", unleashedPin))],
    "one commit for both editions": [invalid, pinnedCatalog(leashed, pinnedEntry("real-skills-unleashed", leashedPin))],
    "moving ref beside a valid pin": [invalid, pinnedCatalog(leashed, moving)],
    "different source type": [invalid, pinnedCatalog({ ...leashed, source: { ...leashed.source, source: "github" } })],
    "different repository": [invalid, pinnedCatalog({ ...leashed, source: { ...leashed.source, url: "https://example.invalid/real-skills" } })],
    "additional source selector": [invalid, pinnedCatalog({ ...leashed, source: { ...leashed.source, path: "./other-plugin" } })],
    "different pins for one edition": [disagree, pinnedCatalog(leashed), pinnedCatalog(pinnedEntry("real-skills-leashed", otherPin))],
    "an edition in one catalog only": [disagree, pinnedCatalog(leashed, unleashed), pinnedCatalog(leashed)],
  };
  for (const [name, [message, ...catalogs]] of Object.entries(cases)) await t.test(name, (t) => {
    assertRejected(t, message, (f) => putCatalogs(f, ...catalogs));
  });
});

function assertRejected(t, message, change) {
  const f = fixture(t);
  assert.equal(f.run().status, 0);
  change(f);
  const before = snapshot(f.root);
  for (const args of [[], ["--check"]]) {
    const result = f.run(...args);
    assert.notEqual(result.status, 0);
    assert.match(result.stderr, message);
    assert.deepEqual(snapshot(f.root), before);
  }
}

test("recursive native roots reject hidden extra skills and symlinked source or output paths", async (t) => {
  const cases = {
    "nested skill": (f) => f.put("skills/engineering/tdd/references/hidden/SKILL.md", "extra skill\n"),
    "source reference symlink": (f) => { rmSync(join(f.root, "skills/engineering/tdd/references/binary.bin")); symlinkSync(join(f.root, "LICENSE"), join(f.root, "skills/engineering/tdd/references/binary.bin")); },
    "source bucket symlink": (f) => { rmSync(join(f.root, "skills/productivity"), {recursive:true}); symlinkSync(join(f.root, "skills/misc"), join(f.root, "skills/productivity")); },
    "native manifest symlink": (f) => { rmSync(join(f.root, ".codex-plugin/plugin.json")); symlinkSync(join(f.root, "LICENSE"), join(f.root, ".codex-plugin/plugin.json")); },
  };
  for (const [name, change] of Object.entries(cases)) await t.test(name, (t) => {
    const f = fixture(t);
    assert.equal(f.run().status, 0);
    change(f);
    const before = snapshot(f.root);
    for (const args of [[], ["--check"]]) {
      assert.notEqual(f.run(...args).status, 0);
      assert.deepEqual(snapshot(f.root), before);
    }
  });
});

test("build projects a packaged icon into Codex interface metadata", (t) => {
  const f = fixture(t);
  f.manifest.icon = "./assets/wayfinder.svg";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  f.put("assets/wayfinder.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>');
  const result = f.run();
  assert.equal(result.status, 0, result.stderr);
  const native = JSON.parse(readFileSync(join(f.root, ".codex-plugin/plugin.json")));
  assert.equal(native.interface.logo, "./assets/wayfinder.svg");
  assert.equal(native.interface.composerIcon, "./assets/wayfinder.svg");
  assert.equal(f.run("--check").status, 0);
});

test("build retains the reviewed icon derivative bytes", (t) => {
  const f = fixture(t);
  f.manifest.icon = "./assets/wayfinder.svg";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  const icon = readFileSync(join(repo, "assets/wayfinder.svg"));
  f.put("assets/wayfinder.svg", icon);
  assert.equal(f.run().status, 0);
  const result = readFileSync(join(f.root, "assets/wayfinder.svg"));
  assert.equal(createHash("sha256").update(result).digest("hex"), "7ca7b400fe3297f0ae20f04d897d967154160d867eca9b6d225ced9d33f54fe7");
});

test("build rejects a missing packaged icon before changing the native manifest", (t) => {
  const f = fixture(t);
  assert.equal(f.run().status, 0);
  f.manifest.icon = "./assets/missing.svg";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  const before = snapshot(f.root);
  assert.notEqual(f.run().status, 0);
  assert.deepEqual(snapshot(f.root), before);
});

test("build refuses unsafe or symlinked icon paths without writing", async (t) => {
  const cases = {
    "path escape": (f) => { f.manifest.icon = "./assets/../LICENSE"; },
    "symbolic link": (f) => {
      f.manifest.icon = "./assets/link.svg";
      mkdirSync(join(f.root, "assets"));
      symlinkSync(join(f.root, "LICENSE"), join(f.root, "assets/link.svg"));
    },
  };
  for (const [name, change] of Object.entries(cases)) await t.test(name, (t) => {
    const f = fixture(t);
    assert.equal(f.run().status, 0);
    change(f);
    f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
    const before = snapshot(f.root);
    assert.notEqual(f.run().status, 0);
    assert.deepEqual(snapshot(f.root), before);
  });
});


test("native manifests identify the fork repository and credit the original author", () => {
  for (const path of [".claude-plugin/plugin.json", ".codex-plugin/plugin.json"]) {
    const manifest = JSON.parse(readFileSync(join(repo, path), "utf8"));
    assert.equal(manifest.repository, "https://github.com/nisavid/real-skills");
    assert.equal(manifest.author.name, "Matt Pocock");
    assert.equal(manifest.license, "MIT");
  }
});

test("native manifests declare the selected variant's icon", () => {
  const claude = JSON.parse(readFileSync(join(repo, ".claude-plugin/plugin.json")));
  const codex = JSON.parse(readFileSync(join(repo, ".codex-plugin/plugin.json")));
  assert.equal(codex.name, claude.name);
  if (claude.name === "real-skills-leashed") {
    assert.equal(claude.icon, "./assets/windflower-nocturne.svg");
    assert.equal(codex.icon, claude.icon);
    assert.equal(codex.interface.logo, "./assets/windflower-nocturne.svg");
    assert.equal(codex.interface.composerIcon, "./assets/windflower-wake.svg");
  } else {
    for (const value of [claude.icon, codex.icon, codex.interface.logo, codex.interface.composerIcon]) assert.equal(value, undefined);
    assert.equal(existsSync(join(repo, "assets/icon-placements.json")), false);
  }
});


test("build uses selected composer artwork independently of listing artwork", (t) => {
  const f = fixture(t);
  f.manifest.icon = "./assets/nocturne.svg";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  f.put("assets/nocturne.svg", "<svg/>");
  f.put("assets/wake.svg", "<svg/>");
  f.put("assets/icon-placements.json", JSON.stringify({composerIcon: "./assets/wake.svg"}));
  f.put("assets/ICON-CREDITS.md", "Credit");
  const result = f.run();
  assert.equal(result.status, 0, result.stderr);
  const native = JSON.parse(readFileSync(join(f.root, ".codex-plugin/plugin.json")));
  assert.equal(native.interface.logo, "./assets/nocturne.svg");
  assert.equal(native.interface.composerIcon, "./assets/wake.svg");
});

test("build rejects selected artwork without its credit", (t) => {
  const f = fixture(t);
  f.manifest.icon = "./assets/nocturne.svg";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  f.put("assets/nocturne.svg", "<svg/>");
  f.put("assets/wake.svg", "<svg/>");
  f.put("assets/icon-placements.json", JSON.stringify({composerIcon: "./assets/wake.svg"}));
  assert.notEqual(f.run().status, 0);
});

test("build rejects duplicate placement keys, including escaped equivalents", (t) => {
  const f = fixture(t);
  f.manifest.icon = "./assets/nocturne.svg";
  f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
  f.put("assets/nocturne.svg", "<svg/>");
  f.put("assets/wake.svg", "<svg/>");
  f.put("assets/ICON-CREDITS.md", "Credit");
  f.put("assets/icon-placements.json", String.raw`{"composerIcon":"./assets/wake.svg","composer\u0049con":"./assets/wake.svg"}`);
  assert.notEqual(f.run().status, 0);
});

test("build rejects invalid or missing selected composer artwork", async (t) => {
  for (const value of ["./assets/../LICENSE", "./assets/missing.svg", null]) await t.test(String(value), (t) => {
    const f = fixture(t);
    f.manifest.icon = "./assets/nocturne.svg";
    f.put(".claude-plugin/plugin.json", JSON.stringify(f.manifest));
    f.put("assets/nocturne.svg", "<svg/>");
    f.put("assets/ICON-CREDITS.md", "Credit");
    f.put("assets/icon-placements.json", JSON.stringify({composerIcon: value}));
    assert.notEqual(f.run().status, 0);
  });
});
