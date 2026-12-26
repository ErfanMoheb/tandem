"""Finding the user's files with Spotlight (`mdfind`), so that "attach my CV" needs no path.

Names first: every word must be in the file's name, any case, accents ignored. When few match, the
text inside files too. Newest first. Only what Spotlight has indexed in the home folder, without
~/Library, hidden folders and the insides of apps and projects' dependencies.
"""

from __future__ import annotations

import os
import re
import subprocess
from collections.abc import Callable, Iterable
from datetime import datetime
from pathlib import Path

CHANGED = "kMDItemFSContentChangeDate"
_ROW = re.compile(rf"^(?P<path>/.*?)\s{{2,}}{CHANGED} = (?P<when>.*)$")
_SKIP = re.compile(r"/\.|/node_modules/|/site-packages/|/__pycache__/|\.(?:app|photoslibrary|bundle|framework)/")
_KINDS = {"pdf": "com.adobe.pdf", "image": "public.image", "photo": "public.image", "picture": "public.image",
          "video": "public.movie", "audio": "public.audio", "folder": "public.folder"}

# whose insides are worth looking into: not programs, logs and settings
_DOCUMENTS = frozenset(["pdf", "doc", "docx", "pages", "txt", "md", "rtf", "rtfd", "odt", "xls", "xlsx", "numbers", "csv", "ppt", "pptx", "key", "html", "htm", "epub", "tex", "eml"])


def _words(query: str) -> list[str]:
    return [w for w in re.split(r"[^\w.-]+", query) if w.strip(".-")]


def by_name(query: str) -> str:
    """The Spotlight query for names. A word that is a kind of file ("pdf") may be the kind."""
    parts = []
    for w in _words(query):
        named = f'kMDItemFSName == "*{w}*"cd'
        kind = _KINDS.get(w.lower().removesuffix("s"))
        parts.append(f'({named} || kMDItemContentTypeTree == "{kind}")' if kind else named)
    return " && ".join(parts) or 'kMDItemFSName == "*"'


def by_text(query: str) -> str:
    return " && ".join(f'kMDItemTextContent == "{w}*"cd' for w in _words(query))


def parse(output: str, home: str) -> list[tuple[str, str]]:
    """(when it changed, path), newest first, from `mdfind -attr`."""
    found = []
    for line in output.splitlines():
        m = _ROW.match(line)
        if m is None:
            continue
        path = m["path"]
        inside = path.removeprefix(home)
        if inside.startswith("/Library/") or _SKIP.search(inside + "/") and not inside.endswith(".app"):
            continue
        found.append((m["when"] if m["when"][:1].isdigit() else "", path))
    return sorted(found, reverse=True)


def describe(rows: Iterable[tuple[str, str]], home: str, now: datetime | None = None) -> list[str]:
    today = (now or datetime.now().astimezone()).date()
    out = []
    for when, path in rows:
        try:
            day = datetime.strptime(when, "%Y-%m-%d %H:%M:%S %z").astimezone().date()
            ago = (today - day).days
            changed = {0: "changed today", 1: "changed yesterday"}.get(ago, f"changed {day.isoformat()}")
        except ValueError:
            changed = "date unknown"
        out.append(f'"{path.replace(home, "~", 1) if path.startswith(home + "/") else path}" ({changed})')
    return out


def _mdfind(folder: str, query: str, timeout_s: float = 4.0) -> str:
    try:
        return subprocess.run(["/usr/bin/mdfind", "-onlyin", folder, "-attr", CHANGED, query],
                              capture_output=True, text=True, timeout=timeout_s, check=False).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _listed(folder: str, words: list[str]) -> list[tuple[str, str]]:
    """The folder itself, for one Spotlight does not index (or not yet: a download just now)."""
    rows = []
    try:
        with os.scandir(folder) as entries:
            for e in entries:
                if not e.name.startswith(".") and all(w.lower() in e.name.lower() for w in words):
                    when = datetime.fromtimestamp(e.stat().st_mtime).astimezone()
                    rows.append((when.strftime("%Y-%m-%d %H:%M:%S %z"), e.path))
    except OSError:
        return []
    return sorted(rows, reverse=True)


def find_files(query: str, folder: str = "", limit: int = 10, *, home: str | None = None,
               run: Callable[[str, str], str] = _mdfind) -> list[str]:
    """Paths (with ~) and when each changed, for the planner. Blocking."""
    home = home or str(Path.home())
    where = os.path.expanduser(folder) if folder else home
    rows = parse(run(where, by_name(query)), home)
    if len(rows) < 3 and _words(query):
        seen = {p for _, p in rows}
        rows += [r for r in parse(run(where, by_text(query)), home)
                 if r[1] not in seen and r[1].rpartition(".")[2].lower() in _DOCUMENTS]
    if folder and not rows:
        rows = _listed(where, _words(query))
    return describe(rows[:limit], home)
