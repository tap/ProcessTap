#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""A baseline: what the work products were at one commit, and that they had passed.

    tools/check_baseline.py [--root DIR]
    tools/check_baseline.py --write NAME --results JUNIT [--purpose TEXT]

A baseline is a record, `example/baselines/NAME.md`, written by `--write` for the commit that
is checked out and committed after it. It holds the commit, the git hash of each configuration
item at that commit (ITEMS below), the decisions in force, the fingerprint of each accepted
requirement, and the trace table with the results of one run of the tests. A tag names a
commit; this says what the commit was good for, in a file a reviewer reads and a check holds.

`--write` refuses a tree with uncommitted changes, a requirement that is not accepted, and a
row of the trace that did not pass. It runs its two neighbours for that, check_decisions.py
and check_trace.py, so it is the one tool here that is not copied alone.

The check fails when a record

1. lacks an item of its head (Commit, Date, Purpose, Decisions, Accepts) or a section, or has
   one twice;
2. names a commit that is not in the history of the one checked out, which needs the whole
   history: a shallow clone fails here and says so; or names the commit of another record;
3. gives a configuration item a hash that is not the item's at that commit, so a record cannot
   be edited into naming other content; or does not list exactly the items that the tool at
   that commit listed (ITEMS there, so the list can grow and an old record cannot shrink);
4. has a Decisions or Accepts line, or a row of its results, that is not what the tools at that
   commit write for that commit: the check unpacks the commit and runs them again;
5. has a result that is not `passed`, or a date that is no date or is before the commit's.

What it cannot hold is the word `passed` itself: the run is over, and the record of it is all
there is. `--write` takes it from a report, and CI runs the same tests on every pull request.

It also prints the configuration status: which items differ now from the newest baseline.
That is information and never a failure; work after a baseline is what a baseline is for.
"""
import argparse
import datetime
import pathlib
import re
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parent.parent
TOOLS = pathlib.Path(__file__).resolve().parent
# Yours to change: where the baselines and the decisions are, the configuration items, and the
# banner of a record --write writes.
BASELINES = "example/baselines"
DECISIONS = "example/decisions.md"
ITEMS = [
    "example/requirements",
    "example/needs.md",
    "example/model",
    "example/design",
    "example/include",
    "example/tests",
    "example/CMakeLists.txt",
    "example/decisions.md",
    "example/plan.md",
    "example/reviews",
    "tools",
    "budgets.toml",
    ".github/workflows",
]
BANNER = "Copyright 2026 Timothy Place"

HEAD_ITEMS = ["Commit", "Date", "Purpose", "Decisions", "Accepts"]


def git(root: pathlib.Path, *arguments: str) -> tuple[int, str]:
    ran = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, text=True, check=False)
    return ran.returncode, ran.stdout.strip()


def hash_at(root: pathlib.Path, commit: str, item: str) -> str | None:
    code, out = git(root, "rev-parse", "--verify", "--quiet", f"{commit}:{item}")
    return out if code == 0 else None


def parse(text: str) -> tuple[dict, dict, list]:
    """A record's head items, its items' hashes and the rows of its results."""
    head = dict(re.findall(r"^- (\w+): (.+(?:\n  .+)*)$", text, re.M))
    hashes = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{40})` \|$", text, re.M))
    results = text.split("\n## Results\n", 1)[1] if "\n## Results\n" in text else ""
    rows = [line.strip() for line in results.split("\n") if line.strip().startswith("|")]
    return head, hashes, rows


def at_commit(root: pathlib.Path, commit: str) -> dict:
    """What the tools at a commit write for that commit: its items, decisions, accepts and trace table."""
    with tempfile.TemporaryDirectory() as holder:
        archive = subprocess.run(["git", "-C", str(root), "archive", commit], capture_output=True, check=False)
        subprocess.run(["tar", "-x", "-C", holder], input=archive.stdout, check=False)
        then = pathlib.Path(holder)

        def ran(tool: str, *arguments: str) -> str:
            if not (then / "tools" / tool).exists():
                return ""
            return subprocess.run([sys.executable, str(then / "tools" / tool), "--root", holder, *arguments],
                                  capture_output=True, text=True, check=False).stdout

        tool = then / "tools/check_baseline.py"
        listed = re.search(r"^ITEMS = \[(.*?)\]", tool.read_text(encoding="utf-8"), re.M | re.S) if tool.exists() else None
        table = [line for line in ran("check_trace.py", "--table").split("\n") if line.startswith("|")]
        uids = [match.group(1) for line in table for match in [re.match(r"\| ([A-Z]+-\d+) ", line)] if match]
        decisions = then / DECISIONS
        return {
            "items": re.findall(r'"([^"]+)"', listed.group(1)) if listed else [],
            "table": table,
            "accepts": ran("check_decisions.py", "--accept", *uids).strip().removeprefix("- Accepts: "),
            "decisions": ", ".join(re.findall(r"^## (D-\d+)", decisions.read_text(encoding="utf-8"), re.M))
            if decisions.exists() else "",
        }


def check_record(root: pathlib.Path, name: str, text: str) -> list:
    failures = []
    head, hashes, rows = parse(text)
    for item in HEAD_ITEMS:
        count = len(re.findall(rf"^- {item}:", text, re.M))
        if count != 1:
            failures.append(f"{name}: no '- {item}:' item" if count == 0 else f"{name}: {count} '- {item}:' items")
    for section in ("## Items", "## Results"):
        if f"\n{section}\n" not in text:
            failures.append(f"{name}: no '{section}' section")
    commit = head.get("Commit", "").strip("`")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        return failures + [f"{name}: its commit is not a full hash"]
    if git(root, "merge-base", "--is-ancestor", commit, "HEAD")[0] != 0:
        shallow = git(root, "rev-parse", "--is-shallow-repository")[1] == "true"
        return failures + [f"{name}: commit {commit[:8]} is not in this history"
                           + (" (the clone is shallow; a baseline needs the whole history)" if shallow else "")]
    then = at_commit(root, commit)
    named = re.findall(r"^\| `([^`]+)` \| `[0-9a-f]{40}` \|$", text, re.M)
    for item in sorted(set(named)):
        if named.count(item) > 1:
            failures.append(f"{name}: {item} is in it {named.count(item)} times")
    for item in then["items"]:
        if item not in hashes:
            failures.append(f"{name}: the configuration item {item} is not in it")
    for item, recorded in hashes.items():
        if item not in then["items"]:
            failures.append(f"{name}: {item} is not a configuration item")
        elif recorded != hash_at(root, commit, item):
            failures.append(f"{name}: {item} is not {recorded[:8]} at commit {commit[:8]}")
    for item in ("Decisions", "Accepts"):
        if item in head and " ".join(head[item].split()) != then[item.lower()]:
            failures.append(f"{name}: its {item} line is not what commit {commit[:8]} gives")
    try:
        if datetime.date.fromisoformat(head.get("Date", "")) < datetime.date.fromisoformat(
                git(root, "show", "-s", "--format=%cs", commit)[1]):
            failures.append(f"{name}: its date is before its commit's")
    except ValueError:
        failures.append(f"{name}: its date is no date")
    data = [row for row in rows[2:]]
    if not data:
        failures.append(f"{name}: it holds no results")
    for row in data:
        verdict = row.rstrip(" |").rsplit("|", 1)[-1].strip()
        if verdict != "passed":
            failures.append(f"{name}: a result is '{verdict}', and a baseline is of what passed")
    if [row.rstrip(" |").rsplit("|", 1)[0].strip() + " |" for row in data] != then["table"][2:]:
        failures.append(f"{name}: its results are not the rows commit {commit[:8]} gives")
    return failures


def newest_of(root: pathlib.Path, records: dict) -> tuple | None:
    """The newest baseline, the one whose commit is latest in history: its name, the commits since, its commit."""
    newest = None
    for name, text in records.items():
        commit = parse(text)[0].get("Commit", "").strip("`")
        code, count = git(root, "rev-list", "--count", f"{commit}..HEAD")
        if code == 0 and (newest is None or int(count) < newest[1]):
            newest = (name, int(count), commit)
    return newest


def status(root: pathlib.Path, records: dict) -> str:
    """Which items differ now from the newest baseline."""
    newest = newest_of(root, records)
    if newest is None:
        return "no baseline yet"
    changed = [item for item in ITEMS if hash_at(root, newest[2], item) != hash_at(root, "HEAD", item)]
    return f"since {newest[0]}, {newest[1]} commits: " + (", ".join(changed) + " changed" if changed else "no item changed")


def write(root: pathlib.Path, name: str, junit: pathlib.Path, purpose: str) -> list:
    if git(root, "status", "--porcelain")[1]:
        return ["the tree has uncommitted changes, so no commit is what would be recorded"]
    release = subprocess.run([sys.executable, str(TOOLS / "check_decisions.py"), "--root", str(root), "--release"],
                             capture_output=True, text=True, check=False)
    if release.returncode != 0:
        return ["check_decisions.py --release fails: " + release.stdout.strip().split("\n")[0]]
    trace = subprocess.run([sys.executable, str(TOOLS / "check_trace.py"), "--root", str(root), "--table",
                            "--results", str(junit)], capture_output=True, text=True, check=False)
    table = [line for line in trace.stdout.split("\n") if line.startswith("|")]
    if trace.returncode != 0 or not table:
        return ["check_trace.py --results fails: " + trace.stdout.strip().split("\n")[-2]]
    uids = [re.match(r"\| ([A-Z]+-\d+) ", line).group(1) for line in table[2:]]
    accepts = subprocess.run([sys.executable, str(TOOLS / "check_decisions.py"), "--root", str(root), "--accept", *uids],
                             capture_output=True, text=True, check=True).stdout.strip()
    decisions = re.findall(r"^## (D-\d+)", (root / DECISIONS).read_text(encoding="utf-8"), re.M)
    commit = git(root, "rev-parse", "HEAD")[1]
    lines = [f"<!-- {BANNER} -->", "", f"# Baseline {name}", "",
             "Written by `tools/check_baseline.py --write`; the check holds every line of it to the commit.", "",
             f"- Commit: `{commit}`", f"- Date: {datetime.date.today().isoformat()}", f"- Purpose: {purpose}",
             f"- Decisions: {', '.join(decisions)}", accepts, "",
             "## Items", "", "| Configuration item | Its git hash at the commit |", "|---|---|"]
    lines += [f"| `{item}` | `{hash_at(root, commit, item)}` |" for item in ITEMS]
    lines += ["", "## Results", "", *table, ""]
    path = root / BASELINES / f"{name}.md"
    if path.exists():
        return [f"{BASELINES}/{name}.md is already there, and a baseline is not rewritten"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"check_baseline: wrote {BASELINES}/{name}.md for commit {commit[:8]}")
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=REPO)
    parser.add_argument("--write", metavar="NAME", help="write the record of the commit that is checked out")
    parser.add_argument("--results", type=pathlib.Path, metavar="JUNIT", help="with --write: a run's report")
    parser.add_argument("--purpose", default="not stated", help="with --write: what the baseline is for")
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    if arguments.write:
        if not arguments.results or not re.fullmatch(r"[\w.-]+", arguments.write):
            parser.error("--write takes a plain NAME and needs --results")
        failures = write(root, arguments.write, arguments.results, arguments.purpose)
        for failure in failures:
            print(f"check_baseline: {failure}")
        return 1 if failures else 0
    records = {path.name: path.read_text(encoding="utf-8") for path in sorted((root / BASELINES).glob("*.md"))}
    failures = [failure for name, text in records.items() for failure in check_record(root, name, text)]
    commits = {}
    for name, text in records.items():
        commits.setdefault(parse(text)[0].get("Commit", ""), []).append(name)
    failures += [f"{' and '.join(names)} name one commit, and a commit has one baseline"
                 for names in commits.values() if len(names) > 1]
    for failure in failures:
        print(f"check_baseline: {failure}")
    print(f"check_baseline: {status(root, records)}")
    print(f"check_baseline: {len(records)} baselines, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
