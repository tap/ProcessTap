#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The decisions: each in one shape, and what was accepted is what is there now.

    tools/check_decisions.py [--root DIR] [--release]
    tools/check_decisions.py --accept MON-001 MON-002 ...    # prints an Accepts: line

A decision is an entry of `example/decisions.md`: a heading `## D-001 Title` and a list with
the items below, in this order. The person who decides reads the entry, not the work behind it.

    - Date: 2026-12-17
    - Question: what was found, in a sentence or two.
    - Options: what could be done about it.
    - Recommended: which, and why.
    - Decision: what the person who decides chose.
    - Changed: what was changed for it, by name.

An entry that accepts requirements has one more item, `- Accepts: MON-001 1a2b3c4d, ...`: each
requirement with the fingerprint of its KIND, WHEN and THEN on the day. The check fails when

1. an entry is malformed: its heading, an item missing or out of order, a date that is no date,
   a number used twice or out of sequence;
2. a requirement is `STATUS: Accepted` and no entry accepts it, or the last entry that does
   has another fingerprint: its promise was changed after it was accepted, so it is Proposed
   again until a new entry accepts the new text;
3. an entry accepts a requirement that does not exist;
4. with `--release`, any requirement is still Proposed: nothing is released on a promise nobody
   accepted.

Who decided is not in the file, because a file cannot prove it. It is in the history: the
entry reaches the main branch by a pull request, and the repository records who merged it.
"""
import argparse
import datetime
import hashlib
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
# Yours to change: where the requirements and the decisions are.
REQUIREMENTS = "example/requirements"
DECISIONS = "example/decisions.md"

ITEMS = ["Date", "Question", "Options", "Recommended", "Decision", "Changed"]


def requirements(root: pathlib.Path) -> dict:
    """Each requirement's status and fingerprint, by UID."""
    found = {}
    for path in sorted((root / REQUIREMENTS).rglob("*.sdoc")):
        for block in path.read_text(encoding="utf-8").split("[REQUIREMENT]")[1:]:
            fields = {}
            for name, long, short in re.findall(r"^([A-Z]+): (?:>>>\n((?:.|\n)*?)\n<<<|(.*))$", block, re.M):
                fields[name] = " ".join((long or short).split())
            if "UID" not in fields:
                found["A requirement with no UID"] = {"status": "", "print": ""}
            elif fields["UID"] in found:
                found[fields["UID"]]["status"] = "written twice"
            else:
                text = "\n".join(fields.get(name, "") for name in ("KIND", "WHEN", "THEN"))
                found[fields["UID"]] = {
                    "status": fields.get("STATUS", ""),
                    "print": hashlib.sha256(text.encode()).hexdigest()[:8],
                }
    return found


def entries(text: str, failures: list) -> list:
    """Each entry as (id, {item: value}); malformed ones are reported and still returned."""
    found = []
    for number, chunk in enumerate(re.split(r"^## ", text, flags=re.M)[1:], 1):
        head, _, body = chunk.partition("\n")
        match = re.fullmatch(r"(D-(\d{3})) \S.*", head.strip())
        if not match:
            failures.append(f"'## {head.strip()}': a decision's heading is '## D-001 Title'")
            continue
        name = match.group(1)
        if int(match.group(2)) != number:
            failures.append(f"{name}: the entries are numbered in order from D-001, and this is entry {number}")
        items = re.findall(r"^- (\w+): (.*(?:\n  .*)*)", body, re.M)
        names = [item for item, _ in items]
        if [item for item in names if item != "Accepts"] != ITEMS:
            failures.append(f"{name}: its items are {names}, not {ITEMS} with Accepts last if at all")
        said = {item: " ".join(value.split()) for item, value in items}
        if any(not value for value in said.values()):
            failures.append(f"{name}: an item is empty")
        try:
            datetime.date.fromisoformat(said.get("Date", ""))
        except ValueError:
            failures.append(f"{name}: its date is not one, as 2026-12-17 is")
        found.append((name, said))
    return found


def check(root: pathlib.Path, release: bool = False) -> tuple:
    failures = []
    wanted = requirements(root)
    path = root / DECISIONS
    decided = entries(path.read_text(encoding="utf-8"), failures) if path.exists() else []
    accepted = {}
    for name, said in decided:
        if "Accepts" not in said:
            continue
        pairs = re.findall(r"(\S+) ([0-9a-f]{8})(?:,|$)", said["Accepts"])
        if not pairs or len(pairs) != len(said["Accepts"].split(",")):
            failures.append(f"{name}: Accepts is 'ID fingerprint, ID fingerprint, ...'")
        for uid, fingerprint in pairs:
            if uid not in wanted:
                failures.append(f"{name}: accepts {uid}, which is not a requirement")
            accepted[uid] = (name, fingerprint)
    for uid, fields in wanted.items():
        if fields["status"] == "written twice" or not fields["print"]:
            failures.append(f"{uid}: a requirement is written once, under a UID")
        elif fields["status"] == "Accepted":
            if uid not in accepted:
                failures.append(f"{uid} is Accepted and no decision accepts it")
            elif accepted[uid][1] != fields["print"]:
                failures.append(f"{uid} is Accepted, and its WHEN, THEN or KIND is not what {accepted[uid][0]} accepted")
        elif release:
            failures.append(f"{uid} is {fields['status'] or 'of no status'}: a release needs it Accepted")
    return failures, wanted, decided


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=REPO)
    parser.add_argument("--release", action="store_true", help="fail on a requirement that is not Accepted")
    parser.add_argument("--accept", nargs="+", metavar="ID", help="print the Accepts: item for these requirements")
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    if arguments.accept:
        wanted = requirements(root)
        missing = [uid for uid in arguments.accept if uid not in wanted]
        if missing:
            print(f"check_decisions: not a requirement: {', '.join(missing)}")
            return 1
        print("- Accepts: " + ", ".join(f"{uid} {wanted[uid]['print']}" for uid in arguments.accept))
        return 0
    failures, wanted, decided = check(root, arguments.release)
    for failure in failures:
        print(f"check_decisions: {failure}")
    count = sum(fields["status"] == "Accepted" for fields in wanted.values())
    print(f"check_decisions: {len(decided)} decisions, {count} of {len(wanted)} requirements accepted, "
          f"{len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
