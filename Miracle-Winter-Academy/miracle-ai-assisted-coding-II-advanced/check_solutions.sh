#!/usr/bin/env bash
# Checks the instructor solutions (instructor tool): for every patch in solutions/, clone
# scpipe.bundle, apply the patch, and run the tests. Also checks that each solution's new
# tests fail on the original code (the fixes really are test-first).
#
#   bash check_solutions.sh [python]      # default: python from the active environment
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
python="${1:-python}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

for patch in "$here"/solutions/*.patch; do
  name="$(basename "$patch" .patch)"
  repo="$work/$name"
  git clone -q "$here/scpipe.bundle" "$repo"
  git -C "$repo" -c user.name=check -c user.email=check@example.invalid am -q "$patch"
  if (cd "$repo" && "$python" -m pytest -q -p no:cacheprovider >/dev/null 2>&1); then
    result="tests pass"
  else
    result="TESTS FAIL"
  fi
  # the solution's tests against the original code: at least one must fail
  rm -rf "$repo/scpipe" && git -C "$repo" checkout -q HEAD~1 -- scpipe   # new files must go too
  if (cd "$repo" && "$python" -m pytest -q -p no:cacheprovider -x >/dev/null 2>&1); then
    original="new tests also pass on the original code (!)"
  else
    original="new tests fail on the original code"
  fi
  printf '%-28s %-12s %s\n' "$name" "$result" "$original"
done
