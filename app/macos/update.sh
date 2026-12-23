#!/bin/bash
# Bring this checkout up to date, build Tandem.app from it, install it and open it again.
# The app runs this for "Update Tandem"; it works in Terminal too.
#
#   app/macos/update.sh           # does nothing when there is nothing new
#   app/macos/update.sh --build   # builds and installs in any case
#
# Exit codes, which the app puts into words (Updater.swift): 0 done, or nothing new; 3 files were
# changed by hand; 4 could not download; anything else: the build failed. The app that is installed
# is replaced only after the new one has been built.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT="$(cd "$HERE/../.." && pwd)"
export APP="${APP:-/Applications/Tandem.app}"
cd "$PROJECT" || exit 1

# All of it is read before any of it runs: the update may change this very file.
main() {
  export GIT_TERMINAL_PROMPT=0
  echo "looking for a newer Tandem"
  git fetch --quiet || exit 4
  local old new
  old="$(git rev-parse HEAD)" || exit 1
  new="$(git rev-parse '@{upstream}')" || exit 1
  if [ "$(git merge-base "$old" "$new" 2>/dev/null)" = "$new" ]; then  # nothing there that isn't here
    if [ "${1:-}" != --build ]; then echo "this is the newest version"; exit 0; fi
  else
    if [ -n "$(git status --porcelain --untracked-files=no)" ]; then echo "files here were changed by hand"; exit 3; fi
    git merge --ff-only --quiet "$new" || exit 3
    git log --oneline --no-decorate "$old..$new"
  fi
  command -v uv >/dev/null || { echo "uv was not found (https://docs.astral.sh/uv/)"; exit 1; }
  uv pip install --quiet --python .venv/bin/python -e ".[macos,live,llm,mcp]" || exit 1
  app/macos/build.sh || exit 1
  open "$APP" || exit 1
  echo "Tandem is up to date"
  exit 0
}
main "$@"
