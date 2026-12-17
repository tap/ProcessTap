#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The length budgets: a work product is at most what one person reviews in one sitting.

    tools/check_budgets.py [--root DIR] [--budgets FILE]

Reads `budgets.toml` at the root of the repository:

    cover = ["**/*.md"]          # every tracked file these name must have a budget

    [[budget]]
    glob = "book/[0-9]*.md"      # matched against the path from the root; ** crosses folders
    words = 2500
    why = "a chapter is read in one sitting"

A file takes the first budget whose glob matches it. A covered file with no budget fails, and
so does a budget that matches no file, so the table cannot go stale in either direction.

A word is a whitespace-separated token with a letter or a digit in it. In Markdown, fenced code
and HTML comments are not counted: the reviewer reads a listing differently, and a banner is not
prose. A fence opens on a line of three or more backticks or tildes and at most a word naming
its language, and closes on a line of the same marks alone; a line that merely starts with
backticks is prose, and a fence left open fails, since everything under it would go uncounted.
A file that is not Markdown has no fences and is counted whole. The files are those git tracks,
so a build's output is never measured.
"""
import argparse
import pathlib
import re
import subprocess
import sys
import tomllib

REPO = pathlib.Path(__file__).resolve().parent.parent


def words(text: str) -> int:
    return sum(1 for token in text.split() if re.search(r"[A-Za-z0-9]", token))


def prose(markdown: str) -> tuple[str, bool]:
    """The text without its HTML comments and its fenced code, and whether a fence is left open."""
    markdown = re.sub(r"<!--.*?-->", "", markdown, flags=re.DOTALL)
    kept, fence = [], None
    for line in markdown.splitlines():
        opens = re.fullmatch(r"\s*(```+|~~~+)\s*[\w{}.+=-]*\s*", line)
        closes = re.fullmatch(r"\s*(```+|~~~+)\s*", line)
        if fence is None and opens:
            fence = opens.group(1)
        elif fence is not None and closes and closes.group(1).startswith(fence):
            fence = None
        elif fence is None:
            kept.append(line)
    return "\n".join(kept), fence is not None


def glob_regex(glob: str) -> re.Pattern:
    """`**/` is any number of folders, `*` and `?` stay inside one, `[...]` is a set."""
    out, i = "", 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out, i = out + r"(?:[^/]+/)*", i + 3
        elif glob[i] == "*":
            out, i = out + r"[^/]*", i + 1
        elif glob[i] == "?":
            out, i = out + r"[^/]", i + 1
        elif glob[i] == "[" and "]" in glob[i:]:
            end = glob.index("]", i)
            out, i = out + glob[i:end + 1], end + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return re.compile(out + r"\Z")


def tracked(root: pathlib.Path) -> list[str]:
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], check=True,
                            capture_output=True, text=True).stdout
    return sorted(name for name in listed.split("\0") if name and (root / name).is_file())


def check(root: pathlib.Path, table: dict, files: list[str]) -> tuple[list[str], list[str]]:
    """(failures, measured lines) for `files`, paths from `root`, against the budgets."""
    failures, measured = [], []
    budgets = table.get("budget", [])
    if not budgets:
        return ["no [[budget]] is stated, so nothing is held"], []
    for entry in budgets:
        if not isinstance(entry.get("words"), int) or entry["words"] <= 0 or not entry.get("glob"):
            return [f"a budget needs a glob and a positive count of words: {entry}"], []
    patterns = [glob_regex(entry["glob"]) for entry in budgets]
    cover = [glob_regex(glob) for glob in table.get("cover", [])]
    used = [False] * len(budgets)
    for name in files:
        index = next((i for i, p in enumerate(patterns) if p.match(name)), None)
        if index is None:
            if any(p.match(name) for p in cover):
                failures.append(f"{name}: no budget names it")
            continue
        used[index] = True
        limit = budgets[index]["words"]
        text, left_open = (root / name).read_text(encoding="utf-8"), False
        if name.endswith(".md"):
            text, left_open = prose(text)
        if left_open:
            failures.append(f"{name}: a fenced block is never closed, so what follows it is not counted")
        count = words(text)
        measured.append(f"{name}: {count} of {limit} words")
        if count > limit:
            failures.append(f"{name}: {count} words, above its budget of {limit}"
                            f" ({budgets[index].get('why', 'no reason stated')})")
    failures += [f"budget {budgets[i]['glob']!r} matches no file"
                 for i, hit in enumerate(used) if not hit]
    return failures, measured


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=pathlib.Path, default=REPO)
    ap.add_argument("--budgets", type=pathlib.Path, help="default: budgets.toml at the root")
    args = ap.parse_args()
    root = args.root.resolve()
    with open(args.budgets or root / "budgets.toml", "rb") as handle:
        table = tomllib.load(handle)
    failures, measured = check(root, table, tracked(root))
    print("\n".join(measured))
    for failure in failures:
        print(f"check_budgets: {failure}", file=sys.stderr)
    print(f"check_budgets: {len(measured)} files, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
