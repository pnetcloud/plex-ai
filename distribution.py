"""Build release archives and independent Git trees from the public plugin export."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

import setup

ROOT = Path(__file__).resolve().parent


def portable(plugin, target):
    """One discoverable skill. Preserve package-relative paths used by native roles."""
    runtime = target / "runtime"
    for folder in ("teams", "skills"):
        shutil.copytree(plugin / folder, runtime / folder)
    for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
        shutil.copyfile(plugin / name, target / name)
    main = runtime / "skills/plex/SKILL.md"
    guide = runtime / "skills/plex-setup/SKILL.md"
    guide.with_name("setup.md").write_text(guide.read_text().split("\n---\n", 1)[1])
    guide.unlink()
    header, body = main.read_text().split("\n---\n", 1)
    header = header.replace("description: Coordinate coding agents", "description: Configure Plex or coordinate coding agents")
    main.unlink()
    entry = """# Plex

Use the `runtime/` directory beside this file as `<plugin-root>` after resolving symlinks.
For setup, refresh, saved defaults or status, use the bundled
[setup guide](runtime/skills/plex-setup/setup.md) for this package.
If the project has no team, offer a PNet preview. Do not write without authorization.
For coordination, follow the instructions below. Read relative package paths from
`<plugin-root>`. Do not load another installation.
"""
    body = body.replace("# Plex\n", entry, 1).replace("](references/", "](runtime/skills/plex/references/")
    (target / "SKILL.md").write_text(header + "\n---\n" + body)
    (target / "README.md").write_text(
        "# Plex AI\n\n[Project website](https://pnet.cloud/projects/plex-ai) · [GitHub](https://github.com/pnetcloud/plex-ai)\n\n"
        "Install this entire plex folder in your client's skills directory. "
        "Ask Plex to preview project setup, then apply and reopen the client. "
        "Python 3.11+ is required. Remove project roles before removing this folder.\n")


def archive(folder, path):
    with zipfile.ZipFile(path, "w") as out:
        for src in sorted(folder.rglob("*")):
            if src.is_symlink():
                raise ValueError(f"Unexpected symlink: {src}")
            if src.is_file():
                info = zipfile.ZipInfo(src.relative_to(folder).as_posix())
                info.external_attr = 0o100644 << 16
                out.writestr(info, src.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


def build(out, tag=None):
    manifests = [ROOT / f"plugins/{host}/.{host}-plugin/plugin.json" for host in setup.CONFIG.HOSTS]
    versions = {json.loads(p.read_bytes())["version"] for p in manifests}
    if len(versions) != 1:
        raise ValueError("Plugin versions disagree")
    version = "v" + versions.pop()
    if tag and tag != version:
        raise ValueError(f"Expected {tag}, found {version}")
    out.mkdir(parents=True, exist_ok=False)
    assets = out / "release"
    assets.mkdir()
    marketplace = out / "marketplace"
    for host in setup.CONFIG.HOSTS:
        package = setup.build_plugin(host)
        dest = marketplace / "plugins" / host
        shutil.copytree(package, dest)
        archive(dest, assets / f"plex-{host}-{version}.zip")
    for index in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"):
        path = marketplace / index
        path.parent.mkdir(parents=True)
        path.write_text((ROOT / index).read_text().replace("./.build/plugins/", "./plugins/"))
    shutil.copyfile(ROOT / "plugins/INSTALL.md", marketplace / "README.md")
    shutil.copyfile(ROOT / "LICENSE", marketplace / "LICENSE")
    skills = out / "portable" / "skills"
    portable(marketplace / "plugins/codex", skills / "plex")
    for name in ("LICENSE", "README.md"):
        shutil.copyfile(skills / "plex" / name, skills.parent / name)
    archive(skills, assets / f"plex-skill-{version}.zip")
    (assets / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(assets.glob("*.zip"))
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for release, portable and marketplace")
    parser.add_argument("--tag")
    args = parser.parse_args()
    build(args.output, args.tag)
