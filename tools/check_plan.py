#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The plan: one page in a fixed shape, whose tables are what the repository does.

    tools/check_plan.py [--root DIR]

The plan is `example/plan.md`. A plan drifts faster than any other work product, because
nothing runs it. This holds the parts of it that have a neighbour. The check fails when

1. a second-level heading is missing or out of order (SECTIONS below);
2. a measure the plan's table names in its first column (`tools/check_*.py`, or a command such
   as `ctest`) does not exist, or the workflow (`.github/workflows/gates.yml`) does not run it
   so that it can fail: a step that is commented out, has a condition other than `always()`,
   is allowed to fail, or ends in `||` does not count, and neither does one piped onward
   without `pipefail`; or the workflow runs a check the plan leaves out; or the workflow does
   not run on a pull request, where the plan enters every measure;
3. a work package names no path, or one that is not in the repository;
4. a work package quotes a budget that is not the one `budgets.toml` gives its path, leaves
   out the one it has, or quotes one for several paths at once;
5. a work package has neither an estimate nor an actual, or an actual and no pull request by
   number.

It does not hold the minutes: an actual is read from the hosting service by the command the
plan quotes, and a check that needs the network is not one a reader can run anywhere. It
reads the workflow as text, not as the service does: a job-level condition, or a step whose
command is right and whose arguments are not (a sanitizer left off), passes.
"""
import argparse
import pathlib
import re
import sys
import tomllib

REPO = pathlib.Path(__file__).resolve().parent.parent
# Yours to change: where the plan and the workflow are.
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


def performed(workflow: str) -> set:
    """The commands the workflow runs so that they can fail: a check's path, or a command's first word."""
    lines = [line for line in workflow.split("\n") if not line.lstrip().startswith("#")]
    found = set()
    for step in re.split(r"(?m)^\s*- (?=[\w-]+:)", "\n".join(lines)):
        conditions = re.findall(r"(?m)^\s*if:\s*(.+?)\s*$", step)
        if re.search(r"(?m)^\s*continue-on-error:\s*true", step) or any(c != "always()" for c in conditions):
            continue
        for line in step.split("\n"):
            line = re.sub(r"\s+#.*$", "", line)
            if "||" in line or (re.search(r"(?<!\|)\|(?!\|)", re.sub(r"^\s*run:\s*\|", "", line))
                                and "pipefail" not in step):
                continue
            for command in re.split(r"&&|;", re.sub(r"^\s*run:\s*\|?", "", line)):
                command = re.sub(r"^\s*(?:\(\s*)?(?:\w+=\S+\s+)*", "", command)
                match = re.match(r"python3\s+(tools/check_\w+\.py)|([\w.-]+)", command)
                if match:
                    found.add(match.group(1) or match.group(2))
    return found


def check(root: pathlib.Path) -> tuple[list, int]:
    failures = []
    text = (root / PLAN).read_text(encoding="utf-8")
    headings = [re.sub(r"^\d+\.\s*", "", h) for h in re.findall(r"^## (.+)$", text, re.M)]
    if headings != SECTIONS:
        failures.append(f"its sections are {headings}, not {SECTIONS}")

    workflow = (root / WORKFLOW).read_text(encoding="utf-8") if (root / WORKFLOW).exists() else ""
    measures = text.split("\n## 3. ", 1)[-1].split("\n## ", 1)[0]
    planned = {name for line in measures.split("\n") if line.lstrip().startswith("|")
               for name in re.findall(r"`([^`]+)`", line.strip().strip("|").split("|")[0])}
    run = performed(workflow)
    if not re.search(r"(?m)^\s*pull_request\b", "\n".join(
            line for line in workflow.split("\n") if not line.lstrip().startswith("#"))):
        failures.append(f"{WORKFLOW} does not run on a pull request, where the plan enters every measure")
    for measure in sorted(planned):
        if measure.startswith("tools/") and not (root / measure).exists():
            failures.append(f"it names {measure}, which does not exist")
        elif measure not in run and measure in workflow:
            failures.append(f"it names {measure} as a measure, and {WORKFLOW} names it and does not run it "
                            "so that it can fail")
        elif measure not in run:
            failures.append(f"it names {measure} as a measure, and {WORKFLOW} does not run it")
    for tool in sorted(name for name in run - planned if name.startswith("tools/check_")):
        failures.append(f"{WORKFLOW} runs {tool}, which the plan does not name")

    with open(root / "budgets.toml", "rb") as handle:
        budgets = [(glob_regex(b["glob"]), b["words"]) for b in tomllib.load(handle).get("budget", [])]
    packages = text.split("\n## 6. Work packages\n", 1)[-1].split("\n## ", 1)[0]
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in packages.split("\n")
            if line.lstrip().startswith("|")]
    rows = [cells for cells in rows if cells[0] != "Work product" and not set(cells[0]) <= set("-: ")]
    for cells in rows:
        if len(cells) != 5:
            failures.append(f"a work package has {len(cells)} columns, not 5: {cells[0]}")
            continue
        product, budget, estimate, actual, pulls = cells
        paths = re.findall(r"`([^`]+)`", product)
        if not paths:
            failures.append(f"a work package names no path: {product}")
        for path in paths:
            if path.startswith("/") or ".." in path.split("/") or not (root / path).exists():
                failures.append(f"a work package names {path}, which is not in the repository")
        mine = next((words for pattern, words in budgets if len(paths) == 1 and pattern.match(paths[0])), None)
        if budget and str(mine) != budget:
            failures.append(f"{product}: its budget is {mine} in budgets.toml, and the plan says {budget}")
        elif not budget and mine is not None:
            failures.append(f"{product}: its budget is {mine} in budgets.toml, and the plan gives none")
        if not estimate and not actual:
            failures.append(f"{product}: neither an estimate nor an actual")
        if actual and not re.fullmatch(r"\d+(, \d+)*", pulls):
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
