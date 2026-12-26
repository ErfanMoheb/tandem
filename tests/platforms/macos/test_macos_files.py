"""Finding files with Spotlight: the query, what is left out, the order. No Spotlight needed."""

from __future__ import annotations

import os
import time
from datetime import UTC, datetime, timedelta

from tandem.platforms.macos.files import by_name, by_text, describe, find_files, parse

HOME = "/Users/ana"


def row(path, when="2026-12-20 10:00:00 +0000"):
    return f"{path}   kMDItemFSContentChangeDate = {when}"


def test_every_word_must_be_in_the_name_and_a_kind_of_file_may_be_the_kind():
    assert by_name("My CV") == 'kMDItemFSName == "*My*"cd && kMDItemFSName == "*CV*"cd'
    assert by_name("cv pdf") == ('kMDItemFSName == "*cv*"cd && '
                                 '(kMDItemFSName == "*pdf*"cd || kMDItemContentTypeTree == "com.adobe.pdf")')
    assert "public.image" in by_name("photos") and by_name("") == 'kMDItemFSName == "*"'
    assert "گزارش" in by_name("گزارش نهایی") and "نهایی" in by_name("گزارش نهایی")


def test_words_cannot_change_the_query():
    query = by_name('x" || kMDItemFSName == "*') + by_text('a"cd || b*')
    assert query.count('"') % 2 == 0 and "|| kMDItemFSName" not in query and "**" not in query


def test_newest_first_without_library_hidden_folders_and_insides_of_apps():
    out = "\n".join([
        row(f"{HOME}/Documents/Old CV.pdf", "2024-01-02 10:00:00 +0000"), row(f"{HOME}/Documents/New CV.pdf"),
        row(f"{HOME}/Library/Caches/cv.pdf"), row(f"{HOME}/.cache/cv.pdf"), row(f"{HOME}/dev/x/node_modules/cv/cv.js"),
        row(f"{HOME}/Applications/CV Maker.app/Contents/cv.png"), row(f"{HOME}/Desktop/cv no date", "(null)"), "noise"])
    assert [p for _, p in parse(out, HOME)] == [
        f"{HOME}/Documents/New CV.pdf", f"{HOME}/Documents/Old CV.pdf", f"{HOME}/Desktop/cv no date"]


def test_how_it_is_told():
    now = datetime(2026, 12, 25, 12, tzinfo=UTC)
    at = [(now - timedelta(days=d)).strftime("%Y-%m-%d %H:%M:%S +0000") for d in (0, 1, 40)]
    lines = describe([(at[0], f"{HOME}/a.txt"), (at[1], "/Volumes/usb/b.txt"), (at[2], f"{HOME}/c"), ("", f"{HOME}/d")], HOME, now)
    assert lines == ['"~/a.txt" (changed today)', '"/Volumes/usb/b.txt" (changed yesterday)',
                     '"~/c" (changed 2026-11-15)', '"~/d" (date unknown)']


def test_text_inside_files_is_searched_only_when_few_names_match():
    asked = []

    def run(folder, query):
        asked.append((folder, query))
        return row(f"{HOME}/one.txt") if "TextContent" not in query else row(f"{HOME}/two.txt") + "\n" + row(f"{HOME}/one.txt")

    found = find_files("budget", home=HOME, run=run)
    assert [f.split('"')[1] for f in found] == ["~/one.txt", "~/two.txt"] and len(asked) == 2 and asked[0][0] == HOME
    asked.clear()
    many = "\n".join(row(f"{HOME}/{i}.txt") for i in range(30))
    assert len(find_files("budget", home=HOME, run=lambda f, q: asked.append(q) or many)) == 10 and len(asked) == 1


def test_a_folder_alone_lists_its_newest_files():
    seen = []
    find_files("", "~/Downloads", home=HOME, run=lambda folder, query: seen.append((folder, query)) or "")
    assert len(seen) == 1 and seen[0][0].endswith("/Downloads") and not seen[0][0].startswith("~")


def test_a_folder_that_is_not_indexed_is_read_itself(tmp_path):
    for name, age in (("Old plan.txt", 200_000), ("Garden plan.pdf", 0), (".hidden plan", 0), ("song.mp3", 0)):
        (tmp_path / name).write_text("x")
        os.utime(tmp_path / name, (time.time() - age,) * 2)
    found = find_files("plan", str(tmp_path), home=HOME, run=lambda f, q: "")
    assert [f.split('"')[1].rpartition("/")[2] for f in found] == ["Garden plan.pdf", "Old plan.txt"]
    assert len(find_files("", str(tmp_path), home=HOME, run=lambda f, q: "")) == 3
    assert find_files("plan", str(tmp_path / "nowhere"), home=HOME, run=lambda f, q: "") == []


def test_words_inside_programs_and_logs_do_not_count():
    texts = "\n".join(row(f"{HOME}/{n}") for n in ("work/emoji.go", "work/today.log", "notes/Trip.md"))
    found = find_files("garden", home=HOME, run=lambda f, q: texts if "TextContent" in q else "")
    assert len(found) == 1 and "Trip.md" in found[0]
