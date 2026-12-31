"""Exercise the archive-provenance CLI with a disposable Git object database."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

REPO = Path(__file__).resolve().parents[2]
RUNNER = REPO / "scripts/check-release-archive-provenance.py"
SOURCE = "c63cbf7f7ceb578eb3d55950cf6bb18bad7f680b"
UPSTREAM = "d1478fcb140db0b93c0c8df17bcfd311844749d0"


@pytest.fixture(scope="module")
def candidate(tmp_path_factory):
    root = tmp_path_factory.mktemp("provenance")
    repo = root / "git"
    subprocess.run(["git", "clone", "--shared", "--no-checkout", str(REPO), str(repo)],
                   check=True, capture_output=True)
    tar = subprocess.check_output(["git", "-C", repo, "-c", "tar.umask=0022", "archive",
                                   "--format=tar", f"--prefix=mattpocock-skills-{SOURCE}/", SOURCE])
    compressed = subprocess.check_output(["gzip", "-n"], input=tar)
    digest = hashlib.sha256(compressed).hexdigest()
    return repo, digest


def invoke(candidate, output, *override):
    repo, digest = candidate
    args = ["--repo", repo, "--source", SOURCE, "--source-sha256", digest,
            "--upstream", UPSTREAM, "--base", "1.3.2", "--release", "1.3.4+from.1.3.2",
            "--output", output]
    return subprocess.run([sys.executable, RUNNER, "build", *args, *override],
                          capture_output=True, text=True, timeout=30)


@pytest.fixture(scope="module")
def completed(candidate, tmp_path_factory):
    output = tmp_path_factory.mktemp("result") / "build"
    result = invoke(candidate, output)
    assert result.returncode == 0, result.stderr
    return output


def test_success_receipt_binds_both_verified_formats(completed):
    receipt = json.loads((completed / "receipt.json").read_bytes())
    assert receipt["source"] == SOURCE
    assert receipt["upstream"] == UPSTREAM
    assert set(receipt["archives"]) == {"agent-plugins", "claude"}
    assert receipt["cleanup"] == "temporary build directory removed"
    assert {entry["skills"] for entry in receipt["archives"].values()} == {27}


@pytest.mark.parametrize("flag,value,message", [
    ("--source", "0" * 40, "unavailable"),
    ("--source-sha256", "0" * 64, "source tar SHA-256 mismatch"),
    ("--source", SOURCE[:12], "full commit"),
])
def test_binding_failure_has_no_pass_receipt(candidate, tmp_path, flag, value, message):
    result = invoke(candidate, tmp_path / "result", flag, value)
    assert result.returncode != 0
    assert message in result.stderr
    assert not (tmp_path / "result/receipt.json").exists()


def test_does_not_overwrite_incomplete_run(candidate, tmp_path):
    output = tmp_path / "result"
    output.mkdir()
    marker = output / "prior-attempt"
    marker.write_text("incomplete")
    result = invoke(candidate, output)
    assert result.returncode != 0
    assert marker.read_text() == "incomplete"
    assert not (output / "receipt.json").exists()


def test_release_only_provenance_refuses_snapshot_before_producing_output(candidate, tmp_path):
    output = tmp_path / "snapshot"
    result = invoke(candidate, output, "--release", "1.3.5-0.snapshot.1+from.1.3.2")
    assert result.returncode != 0
    assert "invalid base or release version" in result.stderr
    assert not output.exists()


def test_unchanged_archive_passes_direct_verification(candidate, completed):
    assert verify(candidate, completed / f"real-skills-leashed-1.3.4+from.1.3.2-claude.zip").returncode == 0


def test_verification_digest_identifies_inspected_zip_after_path_replacement(
        candidate, completed, tmp_path):
    original = (completed / "real-skills-leashed-1.3.4+from.1.3.2-claude.zip").read_bytes()
    path = tmp_path / "archive.zip"
    path.write_bytes(original)
    replacement = path.with_suffix(".next")
    replacement.write_bytes(b"replacement")
    # Replace the file when the ZIP library starts reading a member.
    control = """
import runpy
import sys
from pathlib import Path
from zipfile import ZipFile

path = Path(sys.argv[-1])
replacement = path.with_suffix(".next")
read = ZipFile.read

def replace_then_read(archive, *args, **kwargs):
    if replacement.exists():
        replacement.replace(path)
    return read(archive, *args, **kwargs)

ZipFile.read = replace_then_read
sys.argv.pop(0)
sys.path.insert(0, str(Path(sys.argv[0]).parent))
runpy.run_path(sys.argv[0], run_name="__main__")
"""
    result = verify(candidate, path, python_args=("-c", control))
    assert result.returncode == 0, result.stderr
    assert path.read_bytes() == b"replacement"
    assert json.loads(result.stdout)["sha256"] == hashlib.sha256(original).hexdigest()


def verify(candidate, path, fmt="claude", *, python_args=()):
    repo, digest = candidate
    return subprocess.run(
        [sys.executable, *python_args, RUNNER, "verify", "--repo", repo, "--source", SOURCE,
         "--source-sha256", digest, "--upstream", UPSTREAM, "--base", "1.3.2",
         "--release", "1.3.4+from.1.3.2", "--format", fmt, "--archive", path],
        capture_output=True, text=True, timeout=20)


@pytest.mark.parametrize("change", ["bytes", "mode", "missing", "extra", "duplicate", "collision", "manifest", "provenance"])
def test_direct_git_verification_rejects_corrupt_zip(candidate, completed, tmp_path, change):
    original = completed / "real-skills-leashed-1.3.4+from.1.3.2-claude.zip"
    mutated = tmp_path / "mutated.zip"
    with ZipFile(original) as source, ZipFile(mutated, "w") as output:
        for item in source.infolist():
            name = item.filename
            content = source.read(item)
            if name == "LICENSE":
                if change == "missing":
                    continue
                if change == "bytes":
                    content += b"\n"
                if change == "mode":
                    item.external_attr ^= 0o100 << 16
                if change == "duplicate":
                    with pytest.warns(UserWarning, match="Duplicate name"):
                        output.writestr(item, content)
                        output.writestr(item, content)
                    continue
            if change == "manifest" and name == ".claude-plugin/plugin.json":
                content = json.dumps(dict(json.loads(content), version="0.0.0")).encode()
            if change == "provenance" and name == "RELEASE.json":
                content = json.dumps(dict(json.loads(content), source_revision="0" * 40)).encode()
            output.writestr(item, content)
        if change in {"extra","collision"}:
            output.writestr("extra" if change=="extra" else "LICENSE/child", b"")
    result = verify(candidate, mutated)
    assert result.returncode != 0
    assert "missing or unexpected archive members" in result.stderr or "archive member differs" in result.stderr



def checkout_candidate(candidate, tmp_path):
    repo, _ = candidate
    checkout = tmp_path / "candidate"
    git_command = ["git", "-C", checkout]
    subprocess.run(["git", "clone", "--shared", "--no-checkout", str(repo), str(checkout)],
                   check=True, capture_output=True)
    subprocess.run([*git_command, "checkout", "--detach", SOURCE], check=True, capture_output=True)
    return checkout


def commit_candidate(checkout, *paths):
    git_command = ["git", "-C", checkout]
    subprocess.run([*git_command, "add", "--", *paths], check=True)
    subprocess.run([*git_command, "-c", "user.name=Fixture", "-c",
                    "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                    "commit", "-m", "Set synthetic archive input"], check=True, capture_output=True)
    revision = subprocess.check_output([*git_command, "rev-parse", "HEAD"], text=True).strip()
    raw = subprocess.check_output([*git_command, "-c", "tar.umask=0022", "archive",
                                   "--format=tar", f"--prefix=mattpocock-skills-{revision}/", revision])
    digest = hashlib.sha256(subprocess.check_output(["gzip", "-n"], input=raw)).hexdigest()
    return revision, digest


@pytest.mark.parametrize("omitted,message", [
    ("skills/engineering/ask-matt/unlinked-fixture.txt", "missing or unexpected archive members"),
    ("skills/engineering/Unlisted/SKILL.md", "manifest differs from promoted Git inventory"),
])
def test_export_ignore_cannot_hide_git_inventory(candidate, tmp_path, omitted, message):
    checkout = checkout_candidate(candidate, tmp_path)
    target = checkout / omitted
    target.parent.mkdir(exist_ok=True)
    target.write_text("selected file bytes\n")
    (checkout / ".gitattributes").write_text(f"{omitted} export-ignore\n")
    revision, digest = commit_candidate(checkout, ".gitattributes", omitted)
    output = tmp_path / "result"
    result = invoke((checkout, digest), output, "--source", revision)
    assert result.returncode != 0
    assert message in result.stderr
    assert not (output / "receipt.json").exists()


def test_synthetic_unleashed_build_has_two_layouts_and_no_icon(candidate, tmp_path):
    checkout = checkout_candidate(candidate, tmp_path)
    paths = ("package.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
    for path in paths:
        manifest = checkout / path
        data = json.loads(manifest.read_bytes())
        data["name"] = "real-skills-unleashed"
        manifest.write_text(json.dumps(data) + "\n")
    revision, digest = commit_candidate(checkout, *paths)
    output = tmp_path / "result"
    process = invoke((checkout, digest), output, "--source", revision)
    assert process.returncode == 0, process.stderr
    receipt = json.loads((output / "receipt.json").read_bytes())
    assert all(row["name"] == "real-skills-unleashed" and row["icon"] is None
               for row in receipt["archives"].values())
    assert receipt["icon_derivation"] is None
    for fmt, member in (("agent-plugins", "skills/ask-matt/SKILL.md"),
                        ("claude", "skills/engineering/ask-matt/SKILL.md")):
        with ZipFile(output / f"real-skills-unleashed-1.3.4+from.1.3.2-{fmt}.zip") as archive:
            assert member in archive.namelist()


def test_external_zip_cannot_vouch_for_an_incorrect_tar_digest(candidate, completed, tmp_path):
    modified = tmp_path / "forged.zip"
    incorrect = "0" * 64
    with ZipFile(completed / "real-skills-leashed-1.3.4+from.1.3.2-claude.zip") as source:
        with ZipFile(modified, "w") as output:
            for item in source.infolist():
                data = source.read(item)
                if item.filename == "RELEASE.json":
                    data = json.dumps(dict(json.loads(data), source_sha256=incorrect)).encode()
                output.writestr(item, data)
    result = verify((candidate[0], incorrect), modified)
    assert result.returncode != 0
    assert "source tar SHA-256 mismatch" in result.stderr


def test_external_zip_rejects_normalized_member_name(candidate, completed, tmp_path):
    original = completed / "real-skills-leashed-1.3.4+from.1.3.2-claude.zip"
    regular = tmp_path / "with-sentinel.zip"
    malformed = tmp_path / "malformed.zip"
    with ZipFile(original) as source, ZipFile(regular, "w") as output:
        for item in source.infolist():
            data = source.read(item)
            if item.filename == "LICENSE":
                item.filename = "LICENSE~"
            output.writestr(item, data)
    stored = regular.read_bytes()
    assert stored.count(b"LICENSE~") == 2
    malformed.write_bytes(stored.replace(b"LICENSE~", b"LICENSE\0"))
    result = verify(candidate, malformed)
    assert result.returncode != 0
    assert "archive member name was normalized" in result.stderr


def test_portable_support_file_bytes_are_verified(candidate, completed, tmp_path):
    mutated = tmp_path / "mutated.zip"
    original = completed / "real-skills-leashed-1.3.4+from.1.3.2-agent-plugins.zip"
    member = "skills/ask-matt/PHASE-BOUNDARIES.md"
    with ZipFile(original) as source, ZipFile(mutated, "w") as output:
        assert member in source.namelist()
        for item in source.infolist():
            data = source.read(item)
            output.writestr(item, data + b"\n" if item.filename == member else data)
    result = verify(candidate, mutated, "agent-plugins")
    assert result.returncode != 0
    assert "archive member differs from Git projection" in result.stderr


RELEASE_ARGS = ("1.3.2", "1.3.4+from.1.3.2")
WINDFLOWER = "./assets/windflower-nocturne.svg"
WINDFLOWER_COMPOSER = "./assets/windflower-wake.svg"
LEASHED_ICON_SOURCE = "3095a0674e0d49c07d43c8350230073eab2f8ec0"


def clone_repo(tmp_path):
    repo = tmp_path / "repo"
    subprocess.run(["git", "clone", "--shared", str(REPO), str(repo)], check=True, capture_output=True)
    # Pin a Leashed source that packages Windflower with a placement sidecar, because Unleashed declares no icon.
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "--detach", LEASHED_ICON_SOURCE], check=True, capture_output=True)
    return repo


def write_tree(repo):
    return subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()


def source_tarball(repo, revision):
    """Return the gzip source tarball of revision and its SHA-256."""
    import gzip

    raw = gzip.compress(subprocess.check_output(
        ["git", "-C", str(repo), "-c", "tar.umask=0022", "archive", "--format=tar",
         f"--prefix=real-skills-{revision}/", revision]), mtime=0)
    return raw, hashlib.sha256(raw).hexdigest()


def load_builder(name):
    import importlib.util

    spec = importlib.util.spec_from_file_location(name, REPO / "scripts/build-release-archives.py")
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    return builder


def point_icons(repo, icon, composer=None):
    """Point the Claude icon and native logo at icon and the native composer icon at composer
    (icon by default), and stage both manifests."""
    claude_path = repo / ".claude-plugin/plugin.json"
    claude = json.loads(claude_path.read_text())
    claude["icon"] = icon
    claude_path.write_text(json.dumps(claude))
    native_path = repo / ".codex-plugin/plugin.json"
    native = json.loads(native_path.read_text())
    native["interface"]["logo"] = icon
    native["interface"]["composerIcon"] = composer or icon
    native_path.write_text(json.dumps(native))
    subprocess.run(["git", "-C", str(repo), "add", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json"],
                   check=True)


def write_archives(tmp_path, archives):
    paths = {}
    for fmt in ("agent-plugins", "claude"):
        name = f"real-skills-leashed-1.3.4+from.1.3.2-{fmt}.zip"
        paths[fmt] = tmp_path / name
        paths[fmt].write_bytes(archives[name])
    return paths


def test_verifier_accepts_distinct_icon_candidate_and_rejects_symlink_sidecar(tmp_path):
    import os

    repo = clone_repo(tmp_path)
    rev = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    raw, digest = source_tarball(repo, rev)
    builder = load_builder("icon_builder")
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        from verify_release_archive import verify_archive
        archives, _ = builder.build(raw, digest, rev, *RELEASE_ARGS)
        for fmt, archive in write_archives(tmp_path, archives).items():
            verify_archive(str(repo), rev, digest, *RELEASE_ARGS, fmt, archive)
        composer_path = repo / "assets/windflower-wake.svg"
        for kind in ("missing", "symlink"):
            subprocess.run(["git", "-C", str(repo), "rm", "assets/windflower-wake.svg"], check=True, capture_output=True)
            if kind == "symlink":
                os.symlink("windflower-nocturne.svg", composer_path)
                subprocess.run(["git", "-C", str(repo), "add", "assets/windflower-wake.svg"], check=True)
            tree = subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()
            with pytest.raises(ValueError, match="invalid composer artwork"):
                verify_archive(str(repo), tree, digest, *RELEASE_ARGS, "claude", archive)
            subprocess.run(["git", "-C", str(repo), "reset", "--hard", rev], check=True, capture_output=True)
        sidecar = repo / "assets/icon-placements.json"
        sidecar.unlink()
        sidecar.mkdir()
        (sidecar / "entry").write_text("invalid")
        native_path = repo / ".codex-plugin/plugin.json"
        native = json.loads(native_path.read_text())
        native["interface"]["composerIcon"] = native["interface"]["logo"]
        native_path.write_text(json.dumps(native))
        subprocess.run(["git", "-C", str(repo), "add", "assets/icon-placements.json", ".codex-plugin/plugin.json"], check=True)
        tree = subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()
        with pytest.raises(ValueError, match="invalid icon placements"):
            verify_archive(str(repo), tree, digest, *RELEASE_ARGS, "agent-plugins", archive)
        subprocess.run(["git", "-C", str(repo), "reset", "--hard", rev], check=True, capture_output=True)
        sidecar.unlink()
        os.symlink('{"composerIcon":"./assets/windflower-wake.svg"}', sidecar)
        subprocess.run(["git", "-C", str(repo), "add", "assets/icon-placements.json"], check=True)
        tree = subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()
        with pytest.raises(ValueError, match="invalid icon placements"):
            verify_archive(str(repo), tree, digest, *RELEASE_ARGS, "agent-plugins", archive)
        subprocess.run(["git", "-C", str(repo), "reset", "--hard", rev], check=True, capture_output=True)
        sidecar.write_text('{"composerIcon":"./assets/windflower-nocturne.svg"}')
        subprocess.run(["git", "-C", str(repo), "add", "assets/icon-placements.json"], check=True)
        tree = subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()
        with pytest.raises(ValueError, match="source icon references disagree"):
            verify_archive(str(repo), tree, digest, *RELEASE_ARGS, "agent-plugins", archive)
        subprocess.run(["git", "-C", str(repo), "reset", "--hard", rev], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(repo), "rm", "assets/ICON-CREDITS.md"], check=True, capture_output=True)
        tree = subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()
        with pytest.raises(ValueError, match="missing artwork credit"):
            verify_archive(str(repo), tree, digest, *RELEASE_ARGS, "agent-plugins", archive)
    finally:
        sys.path.pop(0)


def test_verifier_requires_credit_without_placement_sidecar(tmp_path):
    repo = clone_repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "rm", "assets/icon-placements.json"], check=True, capture_output=True)
    point_icons(repo, WINDFLOWER)
    tree = write_tree(repo)
    raw, digest = source_tarball(repo, tree)
    builder = load_builder("credit_builder")
    credit = subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", f"{tree}:assets/ICON-CREDITS.md"])
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        from verify_release_archive import verify_archive
        archives, _ = builder.build(raw, digest, tree, *RELEASE_ARGS)
        for fmt, archive in write_archives(tmp_path, archives).items():
            with ZipFile(archive) as built:
                assert built.read("assets/ICON-CREDITS.md") == credit
                mapping = json.loads(built.read("RELEASE.json"))["source_mapping"]
                assert {"source": "assets/ICON-CREDITS.md", "archive": "assets/ICON-CREDITS.md",
                        "sha256": hashlib.sha256(credit).hexdigest(), "mode": "0o644"} in mapping
            verify_archive(str(repo), tree, digest, *RELEASE_ARGS, fmt, archive)
            for change, message in (("missing", "missing or unexpected archive members"),
                                    ("unmapped", "archive member differs from Git projection")):
                mutated = tmp_path / f"{change}-{archive.name}"
                with ZipFile(archive) as built, ZipFile(mutated, "w") as output:
                    for item in built.infolist():
                        data = built.read(item)
                        if item.filename == "assets/ICON-CREDITS.md" and change == "missing":
                            continue
                        if item.filename == "RELEASE.json" and change == "unmapped":
                            release = json.loads(data)
                            release["source_mapping"] = [row for row in release["source_mapping"]
                                                         if row["source"] != "assets/ICON-CREDITS.md"]
                            data = json.dumps(release).encode()
                        output.writestr(item, data)
                with pytest.raises(ValueError, match=message):
                    verify_archive(str(repo), tree, digest, *RELEASE_ARGS, fmt, mutated)
    finally:
        sys.path.pop(0)


def test_non_wayfinder_icon_without_credit_is_rejected(tmp_path):
    repo = clone_repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "rm", "assets/icon-placements.json", "assets/ICON-CREDITS.md"],
                   check=True, capture_output=True)
    point_icons(repo, WINDFLOWER)
    tree = write_tree(repo)
    raw, digest = source_tarball(repo, tree)
    builder = load_builder("creditless_builder")
    with pytest.raises(ValueError, match="missing artwork credit"):
        builder.build(raw, digest, tree, *RELEASE_ARGS)
    # Build the credit-less ZIPs a builder without the requirement would produce.
    builder.CREDIT_EXEMPT_ICONS = builder.CREDIT_EXEMPT_ICONS | {WINDFLOWER}
    archives, _ = builder.build(raw, digest, tree, *RELEASE_ARGS)
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        from verify_release_archive import verify_archive
        for fmt, archive in write_archives(tmp_path, archives).items():
            with ZipFile(archive) as built:
                assert "assets/ICON-CREDITS.md" not in built.namelist()
            with pytest.raises(ValueError, match="missing artwork credit"):
                verify_archive(str(repo), tree, digest, *RELEASE_ARGS, fmt, archive)
    finally:
        sys.path.pop(0)


def test_wayfinder_icon_without_credit_verifies(tmp_path):
    repo = clone_repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "rm", "assets/icon-placements.json", "assets/ICON-CREDITS.md"],
                   check=True, capture_output=True)
    point_icons(repo, "./assets/wayfinder.svg")
    tree = write_tree(repo)
    raw, digest = source_tarball(repo, tree)
    archives, _ = load_builder("wayfinder_builder").build(raw, digest, tree, *RELEASE_ARGS)
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        from verify_release_archive import verify_archive
        for fmt, archive in write_archives(tmp_path, archives).items():
            with ZipFile(archive) as built:
                assert "assets/ICON-CREDITS.md" not in built.namelist()
            verify_archive(str(repo), tree, digest, *RELEASE_ARGS, fmt, archive)
    finally:
        sys.path.pop(0)


@pytest.mark.parametrize("sidecar", [True, False], ids=["sidecar", "no-sidecar"])
def test_provenance_run_qualifies_icon_source_with_credit(tmp_path, sidecar):
    repo = clone_repo(tmp_path)
    placements = repo / "assets/icon-placements.json"
    paths = [".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "assets/icon-placements.json"]
    if sidecar:
        point_icons(repo, WINDFLOWER, WINDFLOWER_COMPOSER)
        placements.write_text(json.dumps({"composerIcon": WINDFLOWER_COMPOSER}))
    else:
        point_icons(repo, WINDFLOWER)
        placements.unlink()
    revision, digest = commit_candidate(repo, *paths)
    output = tmp_path / "result"
    process = invoke((repo, digest), output, "--source", revision)
    assert process.returncode == 0, process.stderr
    receipt = json.loads((output / "receipt.json").read_bytes())
    assert receipt["status"] == "passed"
    artwork = {WINDFLOWER[2:], "assets/ICON-CREDITS.md"}
    for fmt in ("agent-plugins", "claude"):
        assert receipt["archives"][fmt]["icon"] == WINDFLOWER[2:]
        expected = artwork | ({WINDFLOWER_COMPOSER[2:]} if sidecar and fmt == "agent-plugins" else set())
        with ZipFile(output / f"real-skills-leashed-1.3.4+from.1.3.2-{fmt}.zip") as archive:
            assert {name for name in archive.namelist() if name.startswith("assets/")} == expected
