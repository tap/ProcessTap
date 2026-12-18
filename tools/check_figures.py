#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""A figure the book quotes is the figure its command prints today.

    tools/check_figures.py [--root DIR]

A chapter that says "the file stands at 1,495 words" is right on the day it is written. The
file changes, the chapter does not, and no reader can tell. So a figure a command prints is
marked where it is quoted, with a comment MyST does not publish, on a line of its own above
the passage:

    % holds 1,495: python3 tools/check_budgets.py :: monitor\\.sdoc: (\\d+) of

The figure, then the command, run by the shell from the repository's root, then a regular
expression with one group. The check fails when

  1. the mark is not in that form, or its expression has not exactly one group;
  2. the figure is not written, as the mark writes it, in the REACH lines under the mark:
     a mark whose passage was reworded holds nothing;
  3. the expression matches nothing in what the command printed;
  4. the sum of what the group matched, over every match, is not the figure;
  5. there is no mark at all under BOOK.

A command's exit status is not read: `wc` and a check that fails both print what is counted.
It holds no figure that has no mark, and no figure a command does not print: a measurement of
a seeded change, a time, a figure from another repository. Those are still checked by hand.
"""
import argparse
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent

# Yours to change: where the marked pages are, and how far under a mark its figure may be.
BOOK = "book/*.md"
REACH = 12
SECONDS = 300

MARK = re.compile(r"^% holds\b")
FORM = re.compile(r"^% holds (\S+): (.+?) :: (.+)$")


def run(command: str, root: pathlib.Path, ran: dict) -> str:
    if command not in ran:
        try:
            done = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True,
                                  check=False, timeout=SECONDS)
            ran[command] = done.stdout + done.stderr
        except subprocess.TimeoutExpired:
            ran[command] = ""
    return ran[command]


def check(text: str, root: pathlib.Path, ran: dict) -> tuple[int, list[str]]:
    """The marks of one page: how many there are, and what is wrong with them."""
    lines, failures, marks = text.split("\n"), [], 0
    for number, line in enumerate(lines):
        if not MARK.match(line):
            continue
        marks += 1
        where = f"line {number + 1}"
        form = FORM.match(line)
        if not form:
            failures.append(f"{where}: a mark is '% holds FIGURE: COMMAND :: EXPRESSION'")
            continue
        figure, command, expression = form.groups()
        if not re.fullmatch(r"\d[\d,]*", figure):
            failures.append(f"{where}: {figure} is not a whole number")
            continue
        try:
            pattern = re.compile(expression, re.MULTILINE)
        except re.error as error:
            failures.append(f"{where}: its expression does not compile: {error}")
            continue
        if pattern.groups != 1:
            failures.append(f"{where}: its expression has {pattern.groups} groups, and one is read")
            continue
        under = "\n".join(l for l in lines[number + 1:number + 1 + REACH] if not MARK.match(l))
        if not re.search(rf"(?<![\d,.]){re.escape(figure)}(?![\d,]|\.\d)", under):
            failures.append(f"{where}: {figure} is not written in the {REACH} lines under its mark")
        found = pattern.findall(run(command, root, ran))
        if not found:
            failures.append(f"{where}: `{command}` printed nothing that /{expression}/ matches")
            continue
        try:
            value = sum(int(item.replace(",", "")) for item in found)
        except ValueError:
            failures.append(f"{where}: /{expression}/ matched something that is not a whole number")
            continue
        if value != int(figure.replace(",", "")):
            failures.append(f"{where}: the page says {figure}, and `{command}` gives {value:,}")
    return marks, failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=REPO)
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    ran, total, marks = {}, 0, 0
    for path in sorted(root.glob(BOOK)):
        count, failures = check(path.read_text(encoding="utf-8"), root, ran)
        marks += count
        total += len(failures)
        for failure in failures:
            print(f"{path.relative_to(root)}: {failure}")
    if not marks:
        print(f"check_figures: no figure is marked under {BOOK}")
        total += 1
    print(f"check_figures: {marks} figures, {len(ran)} commands, {total} failures")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
