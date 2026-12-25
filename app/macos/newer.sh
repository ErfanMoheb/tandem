#!/bin/bash
# Is there a newer Tandem than the app that is installed? Only looks: the files of this checkout and
# the app stay as they are. The app asks this by itself (Updater.swift); update.sh does the work.
#
# Exit codes: 10 there is one, and its version is printed; 0 there is none, or none that update.sh
# could put in place by itself; anything else: it could not look.
set -uo pipefail
cd "$(dirname "$0")/../.." || exit 1
APP="${APP:-/Applications/Tandem.app}"
export GIT_TERMINAL_PROMPT=0

git -c http.lowSpeedLimit=100 -c http.lowSpeedTime=20 fetch --quiet || exit 4
new="$(git rev-parse '@{upstream}')" || exit 1
app="$(defaults read "$APP/Contents/Info" TandemCommit 2>/dev/null)"
git cat-file -e "$app^{commit}" 2>/dev/null || app="$(git rev-parse HEAD)" || exit 1
within() { git merge-base --is-ancestor "$1" "$2"; }

within "$new" "$app" && exit 0
if ! within "$new" HEAD; then  # update.sh leaves files alone that were changed by hand, so offer nothing
  within HEAD "$new" && [ -z "$(git status --porcelain --untracked-files=no)" ] || exit 0
fi
# notes and tests alone make no new Tandem
git diff --quiet "$app" "$new" -- pyproject.toml tandem app ':!*.md' && exit 0
git show "$new:pyproject.toml" | sed -n 's/^version = "\(.*\)"/\1/p' | head -1
exit 10
