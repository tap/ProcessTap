#!/usr/bin/env bash
# Copyright 2026 Timothy Place
#
# Fetches the validator tools/check_model.py runs: OpenSysML v0.13.0 (Apache-2.0, a Go binary
# for linux-amd64, from its GitHub release), checked against the SHA-256 its release publishes,
# so a moved release fetches nothing. The repository vendors no tool.
#
#   tools/fetch_opensysml.sh DIR
#
# Prints, on its last line, the environment value check_model.py reads:
#
#   PROCESSTAP_OPENSYSML=<DIR>/sysml
set -euo pipefail

dest="${1:?usage: $0 DIR}"
mkdir -p "$dest"
dest="$(cd "$dest" && pwd)"

url=https://github.com/Open-MBEE/OpenSysML/releases/download/v0.13.0/sysml-linux-amd64.tar.gz
sha256=d62166d9d2757c5a0e7e0ce589d44e922f96b0ad71e211a7d56aa4fdce161740
archive="$dest/sysml-linux-amd64.tar.gz"

# What this prints goes to stderr: stdout is the line a workflow appends to its environment.
if [ ! -f "$archive" ] || ! echo "$sha256  $archive" | sha256sum -c --quiet - >/dev/null 2>&1; then
    curl -sSfL --retry 8 --retry-max-time 300 -o "$archive.part" "$url"
    if ! echo "$sha256  $archive.part" | sha256sum -c --quiet - >&2; then
        echo "::error::$url is not the pinned $sha256" >&2
        exit 1
    fi
    mv "$archive.part" "$archive"
fi
tar -xzf "$archive" -C "$dest" sysml-linux-amd64
mv "$dest/sysml-linux-amd64" "$dest/sysml"
chmod +x "$dest/sysml"

echo "PROCESSTAP_OPENSYSML=$dest/sysml"
