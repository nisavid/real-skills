import hashlib
import io
import json
import stat
import tarfile
import zipfile


REVISION = "0123456789abcdef0123456789abcdef01234567"
ALPHA_SKILL = (
    b"---\nname: alpha\ndescription: Alpha fixture skill\n---\n"
    b"Keep these literal skill bytes.\n"
)
ALPHA_AGENT = (
    b"interface:\n  display_name: Alpha\n"
    b"  short_description: Alpha fixture skill\n"
)
ALPHA_SCRIPT = b"#!/bin/sh\nprintf 'fixture only\\n'\n"
BETA_SKILL = (
    b"---\nname: beta\ndescription: Beta fixture skill\n"
    b"disable-model-invocation: true\n---\n"
    b"Keep these different literal skill bytes.\n"
)
BETA_AGENT = (
    b"interface:\n  display_name: Beta\n"
    b"  short_description: Beta fixture skill\n"
    b"policy:\n  allow_implicit_invocation: false\n"
)
BETA_DATA = b"\x00\xffliteral support bytes\r\n"
LICENSE = b"MIT fixture license\nCopyright (c) 2026 Fixture Author\n"


def source_archive(source_version="1.3.2+from.1.3.1", native_version=None, icon=False,
                   root=None, *, plugin_name="real-skills-leashed"):
    roots = ["./skills/engineering/alpha", "./skills/productivity/beta"]
    manifest = {
        "name": plugin_name,
        "version": source_version,
        "description": "Synthetic release fixture",
        "repository": "https://github.com/nisavid/real-skills",
        "author": {"name": "Fixture Author"},
        "license": "MIT",
        "skills": roots,
    }
    native = dict(manifest, interface={
        "displayName": "Fixture Skills",
        "shortDescription": "Fixture skills",
        "developerName": "Fixture Author",
        "category": "Developer Tools",
    })
    if native_version is not None:
        native["version"] = native_version
    if icon:
        # True selects the historic Wayfinder icon; a string selects that icon path.
        manifest["icon"] = icon if isinstance(icon, str) else "./assets/wayfinder.svg"
        native["interface"].update({"logo": manifest["icon"], "composerIcon": manifest["icon"]})
    files = {
        ".claude-plugin/plugin.json": (json.dumps(manifest).encode(), 0o644),
        ".codex-plugin/plugin.json": (json.dumps(native).encode(), 0o644),
        "package.json": (json.dumps({"name": plugin_name, "version": source_version}).encode(), 0o644),
        "LICENSE": (LICENSE, 0o644),
        "skills/engineering/alpha/SKILL.md": (ALPHA_SKILL, 0o644),
        "skills/engineering/alpha/agents/openai.yaml": (ALPHA_AGENT, 0o644),
        "skills/engineering/alpha/scripts/run.sh": (ALPHA_SCRIPT, 0o755),
        "skills/productivity/beta/SKILL.md": (BETA_SKILL, 0o644),
        "skills/productivity/beta/agents/openai.yaml": (BETA_AGENT, 0o644),
        "skills/productivity/beta/assets/data.bin": (BETA_DATA, 0o644),
    }
    if icon:
        files[manifest["icon"][2:]] = (b'<svg xmlns="http://www.w3.org/2000/svg"/>', 0o644)
    if root is None:
        root = "mattpocock-skills-" + REVISION
    directories = {root}
    for path in files:
        parts = (root + "/" + path).split("/")
        directories.update("/".join(parts[:n]) for n in range(1, len(parts)))
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as archive:
        for directory in sorted(directories):
            info = tarfile.TarInfo(directory)
            info.type = tarfile.DIRTYPE
            info.mode = 0o755
            archive.addfile(info)
        for path, (data, mode) in sorted(files.items()):
            info = tarfile.TarInfo(root + "/" + path)
            info.size = len(data)
            info.mode = mode
            archive.addfile(info, io.BytesIO(data))
    return output.getvalue()


def test_build_separates_source_version_from_upstream_base():
    from release_builder import build

    source = source_archive(source_version="1.3.3+from.1.3.1")
    archives, _report = build(
        source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.3+from.1.3.1"
    )
    for fmt, manifest_path in (
        ("agent-plugins", "plugin.json"),
        ("claude", ".claude-plugin/plugin.json"),
    ):
        with zipfile.ZipFile(io.BytesIO(archives[f"real-skills-leashed-1.3.3+from.1.3.1-{fmt}.zip"])) as archive:
            assert json.loads(archive.read(manifest_path))["version"] == "1.3.3+from.1.3.1"
            provenance = json.loads(archive.read("RELEASE.json"))
            assert provenance["base_version"] == "1.3.1"
            assert provenance["source_version"] == "1.3.3+from.1.3.1"


def test_build_release_versions_in_both_manifests():
    from release_builder import build

    source = source_archive()
    archives, _report = build(
        source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.2+from.1.3.1"
    )
    for fmt, manifest_path in (
        ("agent-plugins", "plugin.json"),
        ("claude", ".claude-plugin/plugin.json"),
    ):
        with zipfile.ZipFile(io.BytesIO(archives[f"real-skills-leashed-1.3.2+from.1.3.1-{fmt}.zip"])) as archive:
            assert json.loads(archive.read(manifest_path))["version"] == "1.3.2+from.1.3.1"


def test_build_preserves_selected_files_in_both_release_layouts():
    from release_builder import build

    source = source_archive()
    archives, _report = build(
        source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.2+from.1.3.1"
    )
    expected_archives = {
        "real-skills-leashed-1.3.2+from.1.3.1-agent-plugins.zip": (
            "plugin.json",
            {
                "skills/alpha/SKILL.md": (ALPHA_SKILL, 0o644),
                "skills/alpha/agents/openai.yaml": (ALPHA_AGENT, 0o644),
                "skills/alpha/scripts/run.sh": (ALPHA_SCRIPT, 0o755),
                "skills/beta/SKILL.md": (BETA_SKILL, 0o644),
                "skills/beta/agents/openai.yaml": (BETA_AGENT, 0o644),
                "skills/beta/assets/data.bin": (BETA_DATA, 0o644),
            },
        ),
        "real-skills-leashed-1.3.2+from.1.3.1-claude.zip": (
            ".claude-plugin/plugin.json",
            {
                "skills/engineering/alpha/SKILL.md": (ALPHA_SKILL, 0o644),
                "skills/engineering/alpha/agents/openai.yaml": (ALPHA_AGENT, 0o644),
                "skills/engineering/alpha/scripts/run.sh": (ALPHA_SCRIPT, 0o755),
                "skills/productivity/beta/SKILL.md": (BETA_SKILL, 0o644),
                "skills/productivity/beta/agents/openai.yaml": (BETA_AGENT, 0o644),
                "skills/productivity/beta/assets/data.bin": (BETA_DATA, 0o644),
            },
        ),
    }
    assert set(archives) == set(expected_archives)
    for filename, (manifest_path, selected) in expected_archives.items():
        with zipfile.ZipFile(io.BytesIO(archives[filename])) as archive:
            expected_members = set(selected) | {manifest_path, "LICENSE", "RELEASE.json"}
            assert set(archive.namelist()) == expected_members
            assert len(archive.infolist()) == len(expected_members)
            for path, (data, mode) in {**selected, "LICENSE": (LICENSE, 0o644)}.items():
                info = archive.getinfo(path)
                assert archive.read(path) == data, path
                assert info.create_system == 3, path
                assert stat.S_ISREG(info.external_attr >> 16), path
                assert stat.S_IMODE(info.external_attr >> 16) == mode, path
            manifest = json.loads(archive.read(manifest_path))
            assert manifest["version"] == "1.3.2+from.1.3.1"
            assert manifest["author"] == {"name": "Fixture Author"}
            if manifest_path == ".claude-plugin/plugin.json":
                assert manifest["displayName"] == "Fixture Skills"
                assert manifest["skills"] == [
                    "./skills/engineering/alpha", "./skills/productivity/beta"
                ]


def test_build_keeps_release_identity_across_source_and_archives():
    from release_builder import build

    version = "1.3.4+from.1.3.2"
    source = source_archive(source_version=version)
    archives, report = build(
        source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.2", version
    )
    assert report["source_version"] == version
    for fmt, manifest_path in (
        ("agent-plugins", "plugin.json"),
        ("claude", ".claude-plugin/plugin.json"),
    ):
        with zipfile.ZipFile(io.BytesIO(archives[f"real-skills-leashed-{version}-{fmt}.zip"])) as archive:
            manifest = json.loads(archive.read(manifest_path))
            assert manifest["version"] == version
            assert manifest["repository"] == "https://github.com/nisavid/real-skills"
            assert manifest["author"] == {"name": "Fixture Author"}
            assert manifest["license"] == "MIT"
            assert json.loads(archive.read("RELEASE.json"))["source_version"] == version


def test_build_packages_icon_bytes_and_references_for_both_providers():
    from release_builder import build

    source = source_archive(icon=True)
    archives, report = build(source, hashlib.sha256(source).hexdigest(), REVISION,
                        "1.3.1", "1.3.2+from.1.3.1")
    for fmt, manifest_path in (("agent-plugins", "plugin.json"),
                               ("claude", ".claude-plugin/plugin.json")):
        with zipfile.ZipFile(io.BytesIO(archives[f"real-skills-leashed-1.3.2+from.1.3.1-{fmt}.zip"])) as archive:
            assert archive.read("assets/wayfinder.svg") == b'<svg xmlns="http://www.w3.org/2000/svg"/>'
            expected = {
                "source": "assets/wayfinder.svg",
                "archive": "assets/wayfinder.svg",
                "sha256": hashlib.sha256(b'<svg xmlns="http://www.w3.org/2000/svg"/>').hexdigest(),
                "mode": "0o644",
            }
            release = json.loads(archive.read("RELEASE.json"))
            name = f"real-skills-leashed-1.3.2+from.1.3.1-{fmt}.zip"
            assert expected in release["source_mapping"]
            assert expected in report["archives"][name]["source_mapping"]
            manifest = json.loads(archive.read(manifest_path))
            if fmt == "claude":
                assert manifest["icon"] == "./assets/wayfinder.svg"
            else:
                interface = manifest["extensions"]["com.openai"]["interface"]
                assert interface["logo"] == interface["composerIcon"] == "./assets/wayfinder.svg"


def test_distinct_icon_placements_and_credit_are_packaged():
    from release_builder import build
    import copy

    output = io.BytesIO()
    root = "mattpocock-skills-" + REVISION
    with tarfile.open(fileobj=io.BytesIO(source_archive(icon=True)), mode="r:gz") as original:
        with tarfile.open(fileobj=output, mode="w:gz") as replacement:
            for item in original:
                item = copy.copy(item)
                data = original.extractfile(item).read() if item.isfile() else None
                if item.name == root + "/.codex-plugin/plugin.json":
                    manifest = json.loads(data)
                    manifest["interface"]["composerIcon"] = "./assets/wake.svg"
                    data = json.dumps(manifest).encode()
                    item.size = len(data)
                replacement.addfile(item, io.BytesIO(data) if data is not None else None)
            for name, data in {"wake.svg": b"<svg/>", "icon-placements.json": b'{"composerIcon":"./assets/wake.svg"}', "ICON-CREDITS.md": b"Credit"}.items():
                entry = tarfile.TarInfo(root + "/assets/" + name)
                entry.mode = 0o644
                entry.size = len(data)
                replacement.addfile(entry, io.BytesIO(data))
    source = output.getvalue()
    archives, _ = build(source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.2+from.1.3.1")
    for fmt in ("agent-plugins", "claude"):
        with zipfile.ZipFile(io.BytesIO(archives[f"real-skills-leashed-1.3.2+from.1.3.1-{fmt}.zip"])) as archive:
            assert archive.read("assets/ICON-CREDITS.md") == b"Credit"
            if fmt == "agent-plugins":
                assert archive.read("assets/wake.svg") == b"<svg/>"
                interface = json.loads(archive.read("plugin.json"))["extensions"]["com.openai"]["interface"]
                assert interface["composerIcon"] == "./assets/wake.svg"


def test_duplicate_placement_keys_are_rejected():
    import pytest
    from release_builder import build
    import copy

    output = io.BytesIO()
    root = "mattpocock-skills-" + REVISION
    with tarfile.open(fileobj=io.BytesIO(source_archive(icon=True)), mode="r:gz") as original:
        with tarfile.open(fileobj=output, mode="w:gz") as replacement:
            for item in original:
                item = copy.copy(item)
                data = original.extractfile(item).read() if item.isfile() else None
                replacement.addfile(item, io.BytesIO(data) if data is not None else None)
            for name, data in {"icon-placements.json": b'{"composerIcon":"./assets/wayfinder.svg","composerIcon":"./assets/wayfinder.svg"}', "ICON-CREDITS.md": b"Credit"}.items():
                entry = tarfile.TarInfo(root + "/assets/" + name)
                entry.mode = 0o644
                entry.size = len(data)
                replacement.addfile(entry, io.BytesIO(data))
    source = output.getvalue()
    with pytest.raises(ValueError, match="duplicate JSON key"):
        build(source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.2+from.1.3.1")


def test_nonregular_placement_sidecar_cannot_fall_back_to_legacy():
    import copy
    import pytest
    from release_builder import build
    source = source_archive(icon=True)
    output = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(source), mode="r:gz") as original:
        with tarfile.open(fileobj=output, mode="w:gz") as replacement:
            for item in original:
                item = copy.copy(item)
                data = original.extractfile(item).read() if item.isfile() else None
                replacement.addfile(item, io.BytesIO(data) if data is not None else None)
            entry = tarfile.TarInfo("mattpocock-skills-" + REVISION + "/assets/icon-placements.json")
            entry.type = tarfile.SYMTYPE
            entry.linkname = "wayfinder.svg"
            replacement.addfile(entry)
    source = output.getvalue()
    with pytest.raises(ValueError):
        build(source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.2+from.1.3.1")


def test_placement_sidecar_without_base_icon_is_rejected():
    import copy
    import pytest
    from release_builder import build

    original_bytes = source_archive()
    output = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(original_bytes), mode="r:gz") as original:
        with tarfile.open(fileobj=output, mode="w:gz") as replacement:
            for item in original:
                item = copy.copy(item)
                data = original.extractfile(item).read() if item.isfile() else None
                replacement.addfile(item, io.BytesIO(data) if data is not None else None)
            root = "mattpocock-skills-" + REVISION
            folder = tarfile.TarInfo(root + "/assets")
            folder.type = tarfile.DIRTYPE
            folder.mode = 0o755
            replacement.addfile(folder)
            data = b'{"composerIcon":"./assets/wake.svg"}'
            entry = tarfile.TarInfo(root + "/assets/icon-placements.json")
            entry.size = len(data)
            entry.mode = 0o644
            replacement.addfile(entry, io.BytesIO(data))
    source = output.getvalue()
    with pytest.raises(ValueError, match="icon placements require an icon"):
        build(source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.2+from.1.3.1")


def with_assets(source, members):
    """Append asset members; a str value adds a symlink to that target."""
    import copy

    root = "mattpocock-skills-" + REVISION
    output = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(source), mode="r:gz") as original:
        with tarfile.open(fileobj=output, mode="w:gz") as replacement:
            names = set()
            for item in original:
                item = copy.copy(item)
                names.add(item.name)
                data = original.extractfile(item).read() if item.isfile() else None
                replacement.addfile(item, io.BytesIO(data) if data is not None else None)
            if root + "/assets" not in names:
                folder = tarfile.TarInfo(root + "/assets")
                folder.type = tarfile.DIRTYPE
                folder.mode = 0o755
                replacement.addfile(folder)
            for name, value in members.items():
                entry = tarfile.TarInfo(root + "/assets/" + name)
                if isinstance(value, str):
                    entry.type = tarfile.SYMTYPE
                    entry.linkname = value
                    replacement.addfile(entry)
                else:
                    data, entry.mode = value
                    entry.size = len(data)
                    replacement.addfile(entry, io.BytesIO(data))
    return output.getvalue()


def build_source(source):
    from release_builder import build

    return build(source, hashlib.sha256(source).hexdigest(), REVISION, "1.3.1", "1.3.2+from.1.3.1")


WINDFLOWER = "./assets/windflower-nocturne.svg"


def test_credit_without_placement_sidecar_is_packaged_in_both_formats():
    credit = b"Artwork credit\n"
    archives, report = build_source(
        with_assets(source_archive(icon=WINDFLOWER), {"ICON-CREDITS.md": (credit, 0o755)}))
    expected = {
        "source": "assets/ICON-CREDITS.md",
        "archive": "assets/ICON-CREDITS.md",
        "sha256": hashlib.sha256(credit).hexdigest(),
        "mode": "0o755",
    }
    for fmt in ("agent-plugins", "claude"):
        name = f"real-skills-leashed-1.3.2+from.1.3.1-{fmt}.zip"
        with zipfile.ZipFile(io.BytesIO(archives[name])) as archive:
            assert archive.read("assets/ICON-CREDITS.md") == credit
            attrs = archive.getinfo("assets/ICON-CREDITS.md").external_attr >> 16
            assert stat.S_ISREG(attrs) and stat.S_IMODE(attrs) == 0o755
            assert expected in json.loads(archive.read("RELEASE.json"))["source_mapping"]
            assert expected in report["archives"][name]["source_mapping"]


def test_wayfinder_credit_is_packaged_when_present():
    credit = b"Artwork credit\n"
    archives, _report = build_source(
        with_assets(source_archive(icon=True), {"ICON-CREDITS.md": (credit, 0o644)}))
    for data in archives.values():
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            assert archive.read("assets/ICON-CREDITS.md") == credit


def test_non_wayfinder_icon_without_credit_is_rejected():
    import pytest

    with pytest.raises(ValueError, match="missing artwork credit"):
        build_source(source_archive(icon=WINDFLOWER))


def test_nonregular_credit_without_placement_sidecar_is_rejected():
    import pytest

    source = with_assets(source_archive(icon=True), {"ICON-CREDITS.md": "wayfinder.svg"})
    with pytest.raises(ValueError, match="missing artwork credit"):
        build_source(source)


def test_placement_sidecar_still_requires_credit():
    import pytest

    source = with_assets(source_archive(icon=True), {
        "icon-placements.json": (b'{"composerIcon":"./assets/wayfinder.svg"}', 0o644)})
    with pytest.raises(ValueError, match="missing artwork credit"):
        build_source(source)


def test_sources_without_credit_or_icon_omit_credit():
    iconless_with_credit = with_assets(source_archive(), {"ICON-CREDITS.md": (b"Credit", 0o644)})
    for source in (source_archive(), source_archive(icon=True), iconless_with_credit):
        archives, report = build_source(source)
        for name, data in archives.items():
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                assert "assets/ICON-CREDITS.md" not in archive.namelist()
            assert all(row["source"] != "assets/ICON-CREDITS.md"
                       for row in report["archives"][name]["source_mapping"])
