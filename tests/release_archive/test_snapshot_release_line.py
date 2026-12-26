"""Exercise real Git ancestry against a local fixture for the canonical SSH transport."""

import gzip
import hashlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import tarfile
from pathlib import Path
from urllib.parse import quote
from zipfile import ZipFile

import pytest
import release_builder

from test_builder_snapshots import retained_source
from test_release_builder import source_archive


REPO = Path(__file__).resolve().parents[2]


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
         "-c", "commit.gpgsign=false", *args],
        text=True, capture_output=True, check=True,
    ).stdout.strip()


@pytest.fixture
def release_graph(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_COUNT", "0")
    monkeypatch.delenv("GIT_CONFIG_PARAMETERS", raising=False)
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file:ssh")
    ambient = tmp_path / "ambient.gitconfig"
    ambient.write_text('[url "https://github.com/"]\n\tinsteadOf = git@github.com:\n')
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(ambient))
    canonical = "git@github.com:nisavid/real-skills.git"
    assert git(tmp_path, "ls-remote", "--get-url", canonical) == (
        "https://github.com/nisavid/real-skills.git"
    )
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    assert git(tmp_path, "ls-remote", "--get-url", canonical) == canonical

    seed = tmp_path / "seed"
    seed.mkdir()
    git(seed, "init", "-q", "-b", "main")
    git(seed, "commit", "-qm", "Initial release", "--allow-empty")
    common = git(seed, "rev-parse", "HEAD")
    remote = tmp_path / "remote.git"
    git(tmp_path, "clone", "-q", "--bare", seed, remote)

    checkout = tmp_path / "checkout"
    git(tmp_path, "clone", "-q", remote, checkout)
    git(checkout, "switch", "-qc", "work")
    git(checkout, "commit", "-qm", "Off-line source", "--allow-empty")
    off_line = git(checkout, "rev-parse", "HEAD")
    git(seed, "commit", "-qm", "Advance remote main", "--allow-empty")
    tip = git(seed, "rev-parse", "HEAD")
    git(seed, "push", str(remote), "main")

    ssh = tmp_path / "ssh-fixture"
    ssh.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "${SNAPSHOT_TEST_FETCH_LOG:?}"\n'
                   'exec git-upload-pack "${SNAPSHOT_TEST_REMOTE:?}"\n')
    ssh.chmod(0o755)
    monkeypatch.setenv("GIT_SSH_COMMAND", shlex.quote(str(ssh)))
    monkeypatch.setenv("GIT_SSH_VARIANT", "simple")
    monkeypatch.setenv("SNAPSHOT_TEST_REMOTE", str(remote))
    monkeypatch.setenv("SNAPSHOT_TEST_FETCH_LOG", str(tmp_path / "ssh.log"))
    git(checkout, "remote", "set-url", "origin", canonical)
    return checkout, remote, common, off_line, tip


@pytest.mark.parametrize("case,standing,ancestry_status", [
    ("on-line", "on-release-line", 0),
    ("off-line", "off-release-line", 1),
    ("fetch-failed", "not-established", None),
    ("shallow", "not-established", None),
    ("wrong-origin", "not-established", None),
    ("missing-source", "not-established", 128),
    ("stale-tracking-ref", "not-established", None),
    ("colliding-tag", "on-release-line", 0),
    ("tag-without-branch", "not-established", None),
    ("grafted-history", "off-release-line", 1),
    ("annotated-tag-source", "not-established", None),
])
def test_snapshot_release_standing_uses_fresh_git_evidence(
    release_graph, monkeypatch, tmp_path, case, standing, ancestry_status,
):
    checkout, remote, common, off_line, tip = release_graph
    source = off_line if case in ("off-line", "grafted-history") else common
    if case == "missing-source":
        source = "f" * 40
    elif case == "fetch-failed":
        monkeypatch.setenv("SNAPSHOT_TEST_REMOTE", str(remote / "absent"))
    elif case == "wrong-origin":
        git(checkout, "remote", "set-url", "origin", str(remote))
    elif case == "shallow":
        checkout = tmp_path / "shallow"
        git(tmp_path, "clone", "-q", "--depth=1", remote.as_uri(), checkout)
        git(checkout, "remote", "set-url", "origin", "git@github.com:nisavid/real-skills.git")
        source = tip
    elif case == "stale-tracking-ref":
        git(checkout, "config", "--unset-all", "remote.origin.fetch")
    elif case in ("colliding-tag", "tag-without-branch"):
        git(remote, "update-ref", "refs/tags/main", common)
        if case == "colliding-tag":
            git(checkout, "fetch", str(remote), "refs/heads/main:refs/heads/fixture-source")
            source = tip
        else:
            git(remote, "update-ref", "-d", "refs/heads/main")
    elif case == "grafted-history":
        grafts = Path(git(checkout, "rev-parse", "--path-format=absolute", "--git-path", "info/grafts"))
        grafts.parent.mkdir(parents=True, exist_ok=True)
        grafts.write_text(f"{tip} {common} {off_line}\n")
        monkeypatch.setenv("GIT_GRAFT_FILE", str(grafts))
    elif case == "annotated-tag-source":
        git(checkout, "tag", "-am", "Packaged source alias", "fixture-tag", common)
        source = git(checkout, "rev-parse", "refs/tags/fixture-tag")
        assert source != common

    observation = release_builder.observe_release_line(checkout, source)
    version = "1.3.5-0.snapshot.3+from.1.3.2"
    raw = source_archive(source_version=version, root=f"real-skills-{source}",
                         plugin_name="real-skills-unleashed")
    _, report = release_builder.build_snapshot(
        raw, hashlib.sha256(raw).hexdigest(), source, "1.3.2", version,
        issued_versions={"real-skills-unleashed": []}, previous_release=None,
        channels=["private-claude"], source_review=None, release_line=observation,
        retained_source=retained_source() if standing == "off-release-line" else None,
    )
    record = report["snapshot_record"]["release_line"]
    assert record["standing"] == standing
    assert record["source_revision"] == source
    assert record["merge_base_exit_status"] == ancestry_status
    if ancestry_status is not None:
        assert record["revision"] == tip
        assert record["fetch_exit_status"] == 0
        assert git(checkout, "rev-parse", "refs/remotes/origin/main") == tip
    elif case in ("fetch-failed", "tag-without-branch"):
        assert record["fetch_exit_status"] != 0
        assert record["revision"] is None
    elif case == "stale-tracking-ref":
        assert git(checkout, "rev-parse", "FETCH_HEAD") == tip
        assert git(checkout, "rev-parse", "refs/remotes/origin/main") == common
        assert record["fetch_exit_status"] == 0
        assert record["revision"] is None
    fetch_log = tmp_path / "ssh.log"
    if case in ("shallow", "wrong-origin"):
        assert not fetch_log.exists()
    else:
        assert "git@github.com" in fetch_log.read_text()


@pytest.mark.parametrize("matching_ref", [True, False], ids=["matching-ref", "different-ref"])
def test_documented_snapshot_commands_bind_the_rules_to_the_queried_ref(
    release_graph, tmp_path, matching_ref,
):
    checkout, _, _, _, tip = release_graph
    docs = (REPO / "docs/agents/release-archives.md").read_text(encoding="utf-8")
    snapshot_section = docs.split("## Prepare a test snapshot\n", 1)[1].split("\n## ", 1)[0]
    blocks = re.findall(r"```sh\n(.*?)\n```", snapshot_section, flags=re.DOTALL)
    observe, = (block for block in blocks if '"$RELEASE_LINE_OBSERVATION"' in block
                and 'builder["observe_release_line"]' in block)
    rules, = (block for block in blocks if '"$RETAINED_REF"' in block)
    build, = (block for block in blocks if 'builder["build_snapshot"]' in block)

    source_version = "1.3.4+from.1.3.2"
    version = "1.3.5-0.snapshot.3+from.1.3.2"
    fixture = source_archive(source_version=source_version, plugin_name="real-skills-unleashed")
    with tarfile.open(fileobj=io.BytesIO(fixture), mode="r:gz") as archive:
        for member in archive:
            if member.isfile():
                target = checkout / member.name.split("/", 1)[1]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.extractfile(member).read())
                target.chmod(member.mode)
    git(checkout, "add", ".")
    git(checkout, "commit", "-qm", "Pinned draft source at its existing package version")
    source = git(checkout, "rev-parse", "HEAD")
    tar_bytes = subprocess.run(
        ["git", "-C", checkout, "-c", "tar.umask=0022", "archive",
         "--format=tar", f"--prefix=real-skills-{source}/", source],
        check=True, capture_output=True,
    ).stdout
    tar = tmp_path / "source.tar.gz"
    tar.write_bytes(gzip.compress(tar_bytes, mtime=0))
    inputs = tmp_path / "inputs.json"
    inputs.write_text(json.dumps({
        "issued_versions": {"real-skills-unleashed": []},
        "previous_release": "1.3.4+from.1.3.2",
        "channels": ["private-claude"],
        "source_review": None,
    }), encoding="utf-8")
    retention = retained_source()
    if not matching_ref:
        retention["ref"] = retention["ref"].replace("snapshot.3", "snapshot.4")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    gh = fake_bin / "gh"
    branch = quote(retention["ref"].removeprefix("refs/heads/"), safe="")
    argv = ["api", "--hostname", "github.com", "--method", "GET",
            f"repos/nisavid/real-skills/rules/branches/{branch}"]
    gh.write_text(f"#!{sys.executable}\nimport json, sys\nassert sys.argv[1:] == {argv!r}\n"
                  f"print(json.dumps({retention['github_rules']!r}))\n")
    gh.chmod(0o755)
    evidence = tmp_path / "retained-source.json"
    output = tmp_path / "snapshot-draft"
    env = dict(os.environ, SOURCE_CHECKOUT=str(checkout), SOURCE_COMMIT=source,
               RELEASE_LINE_OBSERVATION=str(tmp_path / "observation.json"), SOURCE_TAR=str(tar),
               SOURCE_SHA256=hashlib.sha256(tar.read_bytes()).hexdigest(), BASE_VERSION="1.3.2",
               SNAPSHOT_VERSION=version, SNAPSHOT_INPUT=str(inputs), SNAPSHOT_BUILD_DIR=str(output),
               RETAINED_REF=retention["ref"], RETAINED_SOURCE_EVIDENCE=str(evidence),
               LANDING_OR_WITHDRAWAL_ISSUE=retention["landing_or_withdrawal_issue"],
               PATH=str(fake_bin) + os.pathsep + os.environ["PATH"])
    standing = subprocess.run(["sh", "-c", observe], cwd=REPO, env=env, check=True,
                              text=True, capture_output=True, timeout=30)
    assert standing.stdout.strip() == "off-release-line"
    subprocess.run(["sh", "-c", rules], cwd=REPO, env=env, check=True,
                   text=True, capture_output=True, timeout=30)
    assert json.loads(evidence.read_text(encoding="utf-8")) == retention
    result = subprocess.run(["sh", "-c", build], cwd=REPO, env=env,
                            text=True, capture_output=True, timeout=30)
    if not matching_ref:
        assert result.returncode != 0
        assert "exact retained ref" in result.stderr
        assert not output.exists()
        return
    assert result.returncode == 0, result.stderr
    report = json.loads((output / "report.json").read_text(encoding="utf-8"))
    record = report["snapshot_record"]
    assert record["status"] == "draft"
    assert record["source_review"] is None
    assert record["release_line"]["revision"] == tip
    assert record["retained_source"] == retained_source()
    artifacts = sorted(output.glob("*.zip"))
    assert len(artifacts) == 2
    for artifact in artifacts:
        with ZipFile(artifact) as archive:
            manifest = ".claude-plugin/plugin.json" if artifact.name.endswith("-claude.zip") else "plugin.json"
            assert json.loads(archive.read(manifest))["version"] == version
            provenance = json.loads(archive.read("RELEASE.json"))
            assert provenance["source_revision"] == source
            assert provenance["source_version"] == source_version
    assert record["archive_sha256"] == {
        item.name: hashlib.sha256(item.read_bytes()).hexdigest() for item in artifacts
    }
