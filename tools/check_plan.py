#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The plan: one page in a fixed shape, whose tables are what the repository does.

    tools/check_plan.py [--root DIR]

The plan is `example/plan.md`. A plan drifts faster than any other work product, because
nothing runs it. This holds the parts of it that have a neighbour. The check fails when

1. a second-level heading is missing or out of order (SECTIONS below);
2. a tool the plan names as a measure (`tools/check_*.py`) does not exist, or the workflow
   (`.github/workflows/gates.yml`) does not run it; or the workflow runs one the plan leaves out:
   a measure nobody planned, or a planned one nobody performs;
3. a work package names a path that is not in the repository;
4. a work package quotes a budget that is not the one `budgets.toml` gives its path, or
   quotes one for several paths at once;
5. a work package has neither an estimate nor an actual, or an actual and no pull request.

It does not hold the minutes: an actual is read from the hosting service by the command the
plan quotes, and a check that needs the network is not one a reader can run anywhere.
"""
import argparse
import pathlib
import re
import sys
import tomllib

REPO = pathlib.Path(__file__).resolve().parent.parent
PLAN = "example/plan.md"
WORKFLOW = ".github/workflows/gates.yml"
SECTIONS = ["Objectives", "Who does what", "The order of work, and the measures", "Resources",
            "Storage and control", "Work packages", "Monitoring"]


def glob_regex(glob: str) -> re.Pattern:
    """As check_budgets.py reads a glob: `**/` crosses folders, `*` and `?` stay inside one."""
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


def check(root: pathlib.Path) -> tuple[list, int]:
    failures = []
    text = (root / PLAN).read_text(encoding="utf-8")
    headings = [re.sub(r"^\d+\.\s*", "", h) for h in re.findall(r"^## (.+)$", text, re.M)]
    if headings != SECTIONS:
        failures.append(f"its sections are {headings}, not {SECTIONS}")

    workflow = (root / WORKFLOW).read_text(encoding="utf-8") if (root / WORKFLOW).exists() else ""
    planned = set(re.findall(r"`(tools/check_\w+\.py)", text))
    performed = set(re.findall(r"\b(tools/check_\w+\.py)", workflow))
    for tool in sorted(planned):
        if not (root / tool).exists():
            failures.append(f"it names {tool}, which does not exist")
        elif tool not in performed:
            failures.append(f"it names {tool} as a measure, and {WORKFLOW} does not run it")
    for tool in sorted(performed - planned):
        failures.append(f"{WORKFLOW} runs {tool}, which the plan does not name")

    with open(root / "budgets.toml", "rb") as handle:
        budgets = [(glob_regex(b["glob"]), b["words"]) for b in tomllib.load(handle).get("budget", [])]
    packages = text.split("\n## 6. Work packages\n", 1)[-1].split("\n## ", 1)[0]
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in packages.split("\n")
            if line.startswith("| `")]
    for cells in rows:
        if len(cells) != 5:
            failures.append(f"a work package has {len(cells)} columns, not 5: {cells[0]}")
            continue
        product, budget, estimate, actual, pulls = cells
        paths = re.findall(r"`([^`]+)`", product)
        for path in paths:
            if not (root / path).exists():
                failures.append(f"a work package names {path}, which is not in the repository")
        if budget:
            mine = next((words for pattern, words in budgets if len(paths) == 1 and pattern.match(paths[0])), None)
            if str(mine) != budget:
                failures.append(f"{product}: its budget is {mine} in budgets.toml, and the plan says {budget}")
        if not estimate and not actual:
            failures.append(f"{product}: neither an estimate nor an actual")
        if actual and not pulls:
            failures.append(f"{product}: an actual, and no pull request it was read from")
    if not rows:
        failures.append("it has no work package")
    return failures, len(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=REPO)
    root = parser.parse_args().root.resolve()
    failures, count = check(root)
    for failure in failures:
        print(f"check_plan: {PLAN}: {failure}")
    print(f"check_plan: {count} work packages, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
