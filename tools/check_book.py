#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The book builds, every chapter is in it, and what a chapter links to is there.

    tools/check_book.py [--book DIR] [--chapters GLOB] [--no-build]

Three things, each one a way a book goes stale without a reader seeing it:

  1. Every chapter file (`[0-9A-Z]*.md` in the book's folder: chapters and appendices) is named in `myst.yml`'s table of
     contents, and every file the table names exists. A chapter left out of the table is
     written, reviewed and never published.
  2. A link from a chapter to a file resolves, from the chapter's folder, to a file git
     tracks. MyST does not report a link to a file that is not there.
  3. `myst build --md`, given every chapter by name, exits with 0, prints no warning and no
     error, and reports an export for each chapter. MyST's `--strict` does not fail an export
     on an unknown role, an unknown directive or a reference with no target, so this check
     reads its output for them. One Markdown export of a whole project holds a single chapter
     whatever the table names, so each chapter is exported on its own and counted.

The build is `npx --no-install myst`, so it runs the version `package-lock.json` names after
`npm ci` and never fetches another.
"""
import argparse
import fnmatch
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
FINDING = re.compile("⚠|⛔|\\bwarning\\b|\\berror\\b", re.IGNORECASE)
LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?[^)]*\)")


def toc_files(config: str) -> list[str]:
    """The files `myst.yml` names under `toc:`: its `file:` lines, as deep as the table goes."""
    named, depth = [], None
    for line in config.splitlines():
        indent = len(line) - len(line.lstrip())
        if re.fullmatch(r"\s*toc:\s*", line):
            depth = indent
        elif depth is not None and line.strip() and indent <= depth and not line.lstrip().startswith("-"):
            depth = None
        elif depth is not None:
            named += re.findall(r"^\s*-\s*file:\s*(\S+)\s*$", line)
    return named


def check_toc(chapters: list[str], named: list[str], present: set[str]) -> list[str]:
    failures = [f"{name}: a chapter the table of contents does not name"
                for name in chapters if name not in named]
    failures += [f"{name}: named in the table of contents and not there"
                 for name in named if name not in present]
    failures += [f"{name}: named {named.count(name)} times in the table of contents"
                 for name in sorted(set(named)) if named.count(name) > 1]
    return failures


def unfenced(markdown: str) -> str:
    kept, fence = [], None
    for line in markdown.splitlines():
        mark = re.match(r"\s*(```+|~~~+)", line)
        if fence is None and mark:
            fence = mark.group(1)
        elif fence is not None and mark and mark.group(1).startswith(fence):
            fence = None
        kept.append("" if fence is not None or mark else line)
    return "\n".join(kept)


def check_links(name: str, markdown: str, tracked: set[str]) -> list[str]:
    """Links to files from the page `name` (a path from the root) that git does not track."""
    failures = []
    folder = pathlib.PurePosixPath(name).parent
    text = re.sub(r"`[^`\n]*`", "", unfenced(markdown))
    for number, line in enumerate(text.splitlines(), 1):
        for target in LINK.findall(line):
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|#", target):
                continue  # another site, or an anchor in this page, which the build checks
            parts = []
            for part in (folder / target.split("#")[0]).parts:
                if part == "..":
                    if not parts:
                        parts = None
                        break
                    parts.pop()
                elif part != ".":
                    parts.append(part)
            if parts is None or "/".join(parts) not in tracked:
                failures.append(f"{name}:{number}: links to {target}, which is not a tracked file")
    return failures


def check_build(code: int, output: str, chapters: int) -> list[str]:
    failures = [f"myst: {line.strip()}" for line in output.splitlines() if FINDING.search(line)]
    if code != 0:
        failures.append(f"myst build exited with {code}")
    exported = len(re.findall(r"Exported MD\b", output))
    if exported != chapters:
        failures.append(f"myst exported {exported} of {chapters} chapters")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--book", type=pathlib.Path, default=REPO / "book")
    ap.add_argument("--chapters", default="[0-9A-Z]*.md", help="which files are chapters")
    ap.add_argument("--no-build", action="store_true", help="checks 1 and 2 only")
    args = ap.parse_args()
    book = args.book.resolve()
    root = pathlib.Path(subprocess.run(["git", "-C", str(book), "rev-parse", "--show-toplevel"],
                                       check=True, capture_output=True, text=True).stdout.strip())
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], check=True,
                            capture_output=True, text=True).stdout
    tracked = {name for name in listed.split("\0") if name and (root / name).is_file()}
    prefix = book.relative_to(root).as_posix() + "/"
    in_book = {name[len(prefix):] for name in tracked if name.startswith(prefix)}
    chapters = sorted(name for name in in_book if fnmatch.fnmatchcase(name, args.chapters))
    named = toc_files((book / "myst.yml").read_text(encoding="utf-8"))

    failures = check_toc(chapters, named, in_book)
    if not chapters:
        failures.append(f"no chapter matches {args.chapters} in {prefix}")
    for name in named:
        if name in in_book:
            failures += check_links(prefix + name, (book / name).read_text(encoding="utf-8"),
                                    tracked)
    if not args.no_build:
        built = subprocess.run(["npx", "--no-install", "myst", "build", "--md", *named],
                               cwd=book, capture_output=True, text=True, check=False)
        failures += check_build(built.returncode, built.stdout + built.stderr, len(named))
    for failure in failures:
        print(f"check_book: {failure}", file=sys.stderr)
    print(f"check_book: {len(chapters)} chapters, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
