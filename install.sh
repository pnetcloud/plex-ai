#!/usr/bin/env bash
set -euo pipefail

if ! command -v git >/dev/null 2>&1; then
    echo "Plex requires Git. Install Git, then rerun this command." >&2
    exit 127
fi
bootstrap_dir=$(mktemp -d "${TMPDIR:-/tmp}/plex-install.XXXXXX")
trap 'rm -rf "$bootstrap_dir"' EXIT
curl -fsSL https://raw.githubusercontent.com/pnetcloud/plex-ai/main/releases.py \
    -o "$bootstrap_dir/releases.py"

# Bind the downloaded helper to this installer revision before running Python.
helper_sha256="5922ff20bb3f9281d8fdcb8b687f947434d06aed37a3875c88e2222dba981ec6"
if command -v sha256sum >/dev/null 2>&1; then
    actual=$(sha256sum "$bootstrap_dir/releases.py")
elif command -v shasum >/dev/null 2>&1; then
    actual=$(shasum -a 256 "$bootstrap_dir/releases.py")
else
    echo "Plex requires sha256sum or shasum to verify the installer." >&2
    exit 1
fi
if [[ "${actual%% *}" != "$helper_sha256" ]]; then
    echo "Plex installer checksum mismatch. Download the current install.sh and retry." >&2
    exit 1
fi

if command -v uv >/dev/null 2>&1; then
    runner=(uv run --script "$bootstrap_dir/releases.py")
elif command -v python3 >/dev/null 2>&1; then
    runner=(python3 "$bootstrap_dir/releases.py")
else
    echo "Plex requires uv or Python 3.11+." >&2
    exit 127
fi
# Restore terminal input after curl | bash so the existing setup menus remain interactive.
if [[ ! -t 0 ]] && { : </dev/tty; } 2>/dev/null; then
    "${runner[@]}" "$@" </dev/tty
else
    "${runner[@]}" "$@"
fi
