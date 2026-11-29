#!/usr/bin/env bash
# Builds cbc-report.bundle: the exercise repository with its history and branches.
#
#   bash make_bundle.sh
#
# main is built from project/ in seven commits (files added stage by stage);
# each exercise branch is one patch from branches/, applied with `git am`.
# Run it again after changing project/ or a patch. If a patch no longer applies
# (because main changed in the same lines), regenerate it from a branch.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

git init -q -b main "$work/cbc-report"
cd "$work/cbc-report"
git config user.name "MIRACLE Lab"
git config user.email "lab@example.invalid"
git config core.autocrlf false

commit() {  # commit <date> <message> <paths...>
  local date="$1" message="$2"
  shift 2
  for path in "$@"; do
    mkdir -p "$(dirname "$path")"
    cp -R "$here/project/$path" "$path"
    git add "$path"
  done
  GIT_AUTHOR_DATE="$date" GIT_COMMITTER_DATE="$date" git commit -q -m "$message"
}

commit "2026-11-02T10:00:00+01:00" "Start the CBC report: data and README" \
  README.md .gitignore cbc-report.Rproj data/cbc_samples.csv
commit "2026-11-03T14:20:00+01:00" "Add anaemia and neutropenia flags" \
  R/flags.R
commit "2026-11-04T09:45:00+01:00" "Test the flags" \
  tests/run_tests.R tests/testthat/setup-load.R tests/testthat/test-flags.R
commit "2026-11-09T16:10:00+01:00" "Summarise per patient" \
  R/summary.R tests/testthat/test-summary.R
commit "2026-11-10T11:30:00+01:00" "Report script writes results/report.csv" \
  scripts/report.R
commit "2026-11-16T13:05:00+01:00" "Project rules for the agent" \
  CLAUDE.md .claude/settings.json
commit "2026-11-17T08:50:00+01:00" "Optional CI workflow (not switched on)" \
  ci/tests.yml

# Every file in project/ must be part of main.
if [ -n "$(git status --porcelain)" ] || \
   ! diff -rq --exclude=.git --exclude=results "$here/project" . >/dev/null; then
  echo "project/ and the history of main differ: add the missing files to a commit above" >&2
  exit 1
fi

shopt -s nullglob
for patch in "$here"/branches/*.patch; do
  branch="$(basename "$patch" .patch | tr '+' '/')"
  git switch -q -c "$branch" main
  git am -q --committer-date-is-author-date "$patch"
done
git switch -q main

git bundle create -q "$here/cbc-report.bundle" --all
git -C "$work/cbc-report" log --oneline --all --graph
echo "wrote $here/cbc-report.bundle"
