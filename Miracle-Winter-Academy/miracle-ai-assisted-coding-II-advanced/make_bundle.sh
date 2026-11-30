#!/usr/bin/env bash
# Builds scpipe.bundle: the exercise repository with its history (instructor tool).
#
#   bash make_bundle.sh
#
# The history is generated from project/ by tools/build_history.py (fixed dates and
# authors: same commit hashes on every build). Rebuild after any change to project/.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

python3 "$here/tools/build_history.py" "$work/scpipe"
git -C "$work/scpipe" bundle create -q "$here/scpipe.bundle" --all
git -C "$work/scpipe" log --oneline --decorate
echo "wrote $here/scpipe.bundle"
