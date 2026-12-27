# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Select a published Plex release and update a dedicated source checkout."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

REPOSITORY = "https://github.com/pnetcloud/plex-ai.git"
API = "https://api.github.com/repos/pnetcloud/plex-ai/releases"


def message(text, *, error=False):
    stream = sys.stderr if error else sys.stdout
    label = "ERROR" if error else "SOURCE"
    if stream.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb":
        label = f"\033[{'1;31' if error else '1;36'}m{label}\033[0m"
    print(f"\n  [{label}] {text}", file=stream, flush=True)


def published_release(version=None):
    suffix = "/tags/" + urllib.parse.quote(version, safe="") if version else "?per_page=100"
    request = urllib.request.Request(API + suffix, headers={"User-Agent": "Plex Installer"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
    except (OSError, ValueError) as error:
        raise ValueError(f"Cannot look up published Plex releases: {error}") from error
    releases = [data] if version else data
    if not isinstance(releases, list):
        raise ValueError("Invalid GitHub release response")
    candidates = [r for r in releases if isinstance(r, dict) and not r.get("draft") and r.get("published_at")
                  and re.fullmatch(r"v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", r.get("tag_name", ""))]
    if version:
        candidates = [r for r in candidates if r["tag_name"] == version]
    if not candidates:
        raise ValueError("No published Plex release found; use --development only to explicitly select main")
    return max(candidates, key=lambda r: r["published_at"])["tag_name"]


def git(checkout, *args):
    result = subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True, timeout=120)
    if result.returncode:
        raise ValueError(result.stderr.strip() or result.stdout.strip() or "Git command failed")
    return result.stdout.strip()


def resolve_commit(target):
    """Resolve the requested ref separately from the local checkout and its tags."""
    url = API.removesuffix("/releases") + "/commits/" + urllib.parse.quote(target, safe="")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Plex Installer"}), timeout=30) as reply:
        data = json.load(reply)
    sha = data.get("sha") if isinstance(data, dict) else None
    if not isinstance(sha, str) or not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Invalid source commit from GitHub")
    return sha


def approve_source(target, sha, pinned):
    message(f"Source: https://github.com/pnetcloud/plex-ai/commit/{sha} ({target})")
    if pinned is not None:
        if pinned != sha:
            raise ValueError("Requested source commit does not match GitHub")
        return
    if not sys.stdin.isatty():
        raise ValueError("Review the commit and pass --source-commit <full SHA> for unattended setup")
    if input("Download and run setup from this commit? [y/N] ").strip().lower() not in {"y", "yes"}:
        raise ValueError("Source update cancelled")


def verify_setup(checkout, sha):
    if git(checkout, "rev-parse", "HEAD") != sha or git(checkout, "status", "--porcelain"):
        raise ValueError("Checkout changed before setup")
    for name in ("setup.sh", "setup.py", "skills/plex-setup/scripts/resolve_config.py"):
        path = checkout / name
        if path.resolve() != checkout.resolve() / name or not path.is_file():
            raise ValueError(f"Invalid setup file: {name}")
        if git(checkout, "hash-object", "--no-filters", "--", name) != git(checkout, "rev-parse", f"{sha}:{name}"):
            raise ValueError(f"Setup file differs from approved commit: {name}")


def update_checkout(checkout, version=None, development=False, dry_run=False, *, expected=None, target=None):
    if development and version:
        raise ValueError("Choose --release or --development, not both")
    checkout = Path(checkout).expanduser().absolute()
    target = target or ("main" if development else published_release(version))
    if checkout.exists() or checkout.is_symlink():
        if checkout.is_symlink() or not (checkout / ".git").exists():
            raise ValueError(f"Existing directory left unchanged: {checkout}")
        if git(checkout, "remote", "get-url", "origin") not in (REPOSITORY, "git@github.com:pnetcloud/plex-ai.git"):
            raise ValueError(f"Unrelated checkout left unchanged: {checkout}")
        if git(checkout, "status", "--porcelain"):
            raise ValueError("Checkout has local changes; commit or move them before updating")
        try:
            current = json.loads((checkout / "plugins/codex/.codex-plugin/plugin.json").read_text())["version"]
            current = f"v{current}" if isinstance(current, str) and current.strip() else "unknown"
        except (OSError, ValueError, KeyError, TypeError):
            current = "unknown"
        message(f"Plex update: {current} → {target}")
        if dry_run:
            message(f"Would update {checkout} to {target}")
            return target
        message(f"Fetching {target} → {checkout}")
        ref = "refs/heads/main" if development else f"refs/tags/{target}"
        git(checkout, "fetch", "--no-tags", REPOSITORY, ref)
        fetched = git(checkout, "rev-parse", "FETCH_HEAD^{commit}")
        if expected and fetched != expected:
            raise ValueError("Fetched commit differs from approved commit")
        git(checkout, "checkout", "--detach", fetched)
    else:
        message(f"Plex install: not installed → {target}")
        if dry_run:
            message(f"Would install {target} in {checkout}")
            return target
        checkout.parent.mkdir(parents=True, exist_ok=True)
        message(f"Downloading {target} → {checkout}")
        result = subprocess.run(["git", "clone", "--no-checkout", "--branch", target, REPOSITORY, str(checkout)],
                                capture_output=True, text=True, timeout=120)
        if result.returncode:
            raise ValueError("Could not download Plex: " + (result.stderr.strip() or result.stdout.strip()))
        fetched = git(checkout, "rev-parse", "HEAD")
        if expected and fetched != expected:
            raise ValueError("Downloaded commit differs from approved commit")
        git(checkout, "checkout", "--detach", fetched)
    message(f"Plex source: {target} ({git(checkout, 'rev-parse', '--short', 'HEAD')})")
    return target


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--checkout", type=Path, default=Path.home() / ".local/share/plex-ai")
    parser.add_argument("--release", help="Published tag, for example v0.2.0; default: newest published release, including previews")
    parser.add_argument("--source-commit", help="Approve this exact full GitHub commit for unattended setup")
    parser.add_argument("--development", action="store_true", help="Explicitly use main instead of a release")
    parser.add_argument("--dry-run", action="store_true", help="Preview source selection without checkout or setup writes")
    args, setup_args = parser.parse_known_args(argv)
    try:
        if args.release and args.development:
            raise ValueError("Choose --release or --development, not both")
        target = "main" if args.development else published_release(args.release)
        sha = resolve_commit(target)
        if args.dry_run:
            update_checkout(args.checkout, args.release, args.development, True, target=target)
            message(f"Source commit: {sha}")
            return 0
        approve_source(target, sha, args.source_commit)
        args.checkout = args.checkout.expanduser().absolute()
        update_checkout(args.checkout, args.release, args.development, expected=sha, target=target)
        verify_setup(args.checkout, sha)
        return subprocess.call([str(args.checkout / "setup.sh"), *setup_args])
    except (EOFError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        message(f"Plex update stopped: {error}", error=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
