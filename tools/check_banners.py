#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The banner, and no licence until one is chosen.

    tools/check_banners.py [--root DIR] [--holder NAME]

Every file git tracks that is Markdown, C, C++, Python, CMake, TOML, YAML or a `.txt` list carries the line
`Copyright <year> <holder>` in its language's comment within its first three lines (a `#!`
line, or a `/// @file` line and a bare `//`, may stand above it). No tracked file is a licence
file, and none carries a licence identifier: the maintainer has chosen no licence, and a
header that names one would grant what was not decided.

A file of a kind the check does not know is listed, so the reader sees what it did not read.
"""
import argparse
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
HOLDER = "Timothy Place"

COMMENT = {
    ".md": "<!-- {} -->",
    ".c": "// {}", ".h": "// {}", ".cpp": "// {}", ".hpp": "// {}",
    ".sysml": "// {}", ".sh": "# {}", ".py": "# {}", ".cmake": "# {}", ".txt": "# {}", ".toml": "# {}", ".yml": "# {}", ".yaml": "# {}",
}
NAMED = {"CMakeLists.txt": "# {}", ".gitignore": "# {}"}
LICENCE_FILE = re.compile(r"(?i)^(licen[cs]e|copying|unlicense)(\.|$)")
# Written in two pieces so that this file does not carry the string it refuses.
IDENTIFIER = re.compile("SPDX-" + "License-Identifier")


def tracked(root: pathlib.Path) -> list[str]:
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], check=True,
                            capture_output=True, text=True).stdout
    return sorted(name for name in listed.split("\0") if name and (root / name).is_file())


def check(root: pathlib.Path, files: list[str], holder: str) -> tuple[list[str], list[str]]:
    """(failures, files of a kind the check does not read) for `files`, paths from `root`."""
    failures, unread = [], []
    for name in files:
        path = pathlib.PurePosixPath(name)
        if LICENCE_FILE.match(path.name):
            failures.append(f"{name}: a licence file, and no licence is chosen")
            continue
        form = NAMED.get(path.name) or COMMENT.get(path.suffix)
        if form is None:
            unread.append(name)
            continue
        try:
            text = (root / name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            failures.append(f"{name}: not UTF-8 text")
            continue
        if IDENTIFIER.search(text):
            failures.append(f"{name}: carries a licence identifier, and no licence is chosen")
        banner = re.compile(re.escape(form).replace(r"\{\}", r"Copyright \d{4} " + re.escape(holder))
                            + r"\s*\Z")
        if not any(banner.match(line) for line in text.splitlines()[:3]):
            failures.append(f"{name}: no '{form.format('Copyright <year> ' + holder)}'"
                            " in its first three lines")
    return failures, unread


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=pathlib.Path, default=REPO)
    ap.add_argument("--holder", default=HOLDER)
    args = ap.parse_args()
    root = args.root.resolve()
    files = tracked(root)
    failures, unread = check(root, files, args.holder)
    for name in unread:
        print(f"check_banners: not read: {name}")
    for failure in failures:
        print(f"check_banners: {failure}", file=sys.stderr)
    print(f"check_banners: {len(files) - len(unread)} files read, {len(unread)} not read,"
          f" {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
