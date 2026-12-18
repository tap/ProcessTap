#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The trace: every requirement and every unit of design has a test that is built and run.

    tools/check_trace.py [--root DIR] [--table] [--results JUNIT]

A test says what it is for in a comment directly above its function:

    // @relation(MON-002, MON-012, scope=function)
    void bursts() {

A test that is a whole file, compiled and checked but with no function to call, says so once,
anywhere in the file: `// @relation(MON-010, scope=file)`.

The names are requirements (the UIDs of `example/requirements/*.sdoc`) or units of a design
(the anchors of `example/design/*.md`). The check fails when

1. a marker is malformed, or the line under it is not the start of a function;
2. a marker names something that is neither a requirement nor a unit;
3. a requirement, Promise or Limit, has no test: a limit nobody pins is a limit nobody knows;
4. a unit has no test: the code is held to the design by tests, so an untested unit is a
   design the code may have left;
5. a test cannot run: its file is not named in the build (`example/CMakeLists.txt`), or its
   function is never called in its file outside a comment (a marker of scope=file needs the
   build alone);
6. a test file has a conditional directive (`#if`, `#ifdef`, `#else` and their kin): what the
   preprocessor may take out, this check would still count as built and called;
7. a line of a design has a unit's anchor and is not the anchor alone, so that the unit would
   be missed here.

The check reads text and runs nothing. A call the compiler never reaches (`if (false)`) still
counts as a call; what a test did is in its printed lines, which check_design.py --printed-by
holds to the design.

8. a stakeholder need (NEEDS, a page of `## STK-001 Title` sections, each with a line
   `- Answered by: MON-001, ...`) is answered by no requirement or by one that does not exist,
   or a requirement answers no need. With no system above the software this is the
   traceability its requirements have upward; set NEEDS to "" where system requirements are
   traced by other means.

`--table` prints the whole chain for each requirement: the parts the architecture model gives
it to, the units that answer it, and the tests. The other links of that chain are held by
check_model.py (requirement to part) and check_design.py (part to unit); this one closes it.

`--tables` prints that table and two more. One is each need with the requirements that answer
it. The other is each part of the model with its units and the tests that name them: the
verification of a component against the architecture, derived, since a unit belongs to one
part and a test names its units.

`--results` takes the report of a run (`ctest --output-junit FILE`) and adds a result to each
row: a test file's result is that of every test of the run whose name starts with the file's,
so `level_numbers.cpp` answers for `level_numbers` and `level_numbers_are_the_designs`. The
check then fails as well when a requirement has a test that failed or that the run did not
hold: a trace says what would be verified, and a result says that it was.
"""
import argparse
import pathlib
import re
import sys
import xml.etree.ElementTree

REPO = pathlib.Path(__file__).resolve().parent.parent
# Yours to change: where the requirements, designs, model file, tests, build file and the
# stakeholder needs are (NEEDS = "" where requirements trace up by other means).
REQUIREMENTS = "example/requirements"
DESIGNS = "example/design"
MODEL = "example/model/monitor.sysml"
TESTS = "example/tests"
BUILD = "example/CMakeLists.txt"
NEEDS = "example/needs.md"

MARKER = re.compile(r"^\s*//\s*@relation\((.*)\)\s*$")
FUNCTION = re.compile(r"^\s*[\w:<>,&*\s]+?\b(\w+)\s*\([^;]*$")


def requirements(root: pathlib.Path) -> dict:
    """Each requirement's kind and title, by UID."""
    found = {}
    for path in sorted((root / REQUIREMENTS).rglob("*.sdoc")):
        for block in path.read_text(encoding="utf-8").split("[REQUIREMENT]")[1:]:
            fields = dict(re.findall(r"^(UID|TITLE|KIND|STATUS): (.+)$", block, re.M))
            if "UID" in fields:
                found[fields["UID"]] = fields
    return found


def units(root: pathlib.Path, failures: list | None = None) -> dict:
    """Each unit's design, part and the requirements it answers, by ID."""
    found = {}
    for path in sorted((root / DESIGNS).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for number, line in enumerate(text.split("\n")):
            if re.search(r'<a id="[A-Z]+-U\d+"', line) and not re.fullmatch(r'<a id="[A-Z]+-U\d+"></a>', line):
                if failures is not None:
                    failures.append(f"{DESIGNS}/{path.name}:{number + 1}: a unit's anchor is not alone on"
                                    " its line, so the unit is not read")
        for match in re.finditer(r'<a id="([A-Z]+-U\d+)"></a>\n(.*?)(?=\n<a id=|\n## )', text, re.S):
            part = re.search(r"^- Part: `?(\w+)", match.group(2), re.M)
            answers = re.search(r"^- Answers: (.*)$", match.group(2), re.M)
            found[match.group(1)] = {
                "design": path.name,
                "part": part.group(1) if part else "",
                "answers": re.findall(r"[A-Z]+-\d+", answers.group(1)) if answers else [],
            }
    return found


def parts(root: pathlib.Path) -> dict:
    """The parts the model gives each requirement to."""
    path = root / MODEL
    if not path.exists():
        return {}
    text = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
    usage = dict(re.findall(r"\bpart (\w+)\s*:\s*(\w+)\s*[;{]", text))
    found = {}
    for requirement, name in re.findall(r"satisfy '([^']+)' by (\w+)\s*;", text):
        found.setdefault(requirement, []).append(usage.get(name, name))
    return found


def needs(root: pathlib.Path) -> dict:
    """Each stakeholder need as its title and the requirements its 'Answered by' line names."""
    path = root / NEEDS
    if not NEEDS or not path.exists():
        return {}
    found = {}
    for chunk in re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
        head, _, body = chunk.partition("\n")
        match = re.match(r"([A-Z]+-\d+)\s+(.*)", head.strip())
        if match:
            answered = re.search(r"^- Answered by:(.*)$", body, re.M)
            found[match.group(1)] = {"title": match.group(2),
                                     "answers": re.findall(r"[A-Z]+-\d+", answered.group(1)) if answered else []}
    return found


def tests(root: pathlib.Path, failures: list) -> list:
    """Each marked test as (file, function, names)."""
    build = (root / BUILD).read_text(encoding="utf-8") if (root / BUILD).exists() else ""
    found = []
    for path in sorted((root / TESTS).glob("*.cpp")):
        lines = path.read_text(encoding="utf-8").split("\n")
        where = f"{TESTS}/{path.name}"
        code = [re.sub(r"//.*", "", line) for line in re.sub(
            r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), "\n".join(lines), flags=re.S).split("\n")]
        for number, line in enumerate(code):
            if re.match(r"\s*#\s*(if|ifdef|ifndef|elif|else)\b", line):
                failures.append(f"{where}:{number + 1}: a conditional directive, and what it removes"
                                " would still count as a test")
        for number, line in enumerate(lines):
            if "@relation" not in line:
                continue
            marker = MARKER.match(line)
            names = [name.strip() for name in marker.group(1).split(",")] if marker else []
            scope = names[-1] if names else ""
            if not marker or scope not in ("scope=function", "scope=file") or len(names) < 2 or "" in names:
                failures.append(f"{where}:{number + 1}: not '// @relation(ID, ..., scope=function)' or scope=file")
                continue
            if not re.search(rf"\b{re.escape(path.stem)}\b", build):
                failures.append(f"{where}: the build ({BUILD}) does not name this file, so its tests do not run")
            if scope == "scope=file":
                found.append((where, None, names[:-1]))
                continue
            function = FUNCTION.match(lines[number + 1]) if number + 1 < len(lines) else None
            if not function:
                failures.append(f"{where}:{number + 1}: the line under the marker does not start a function")
                continue
            name = function.group(1)
            calls = sum(len(re.findall(rf"\b{name}\s*\(", other)) for other in code) - 1
            if calls < 1:
                failures.append(f"{where}:{number + 2}: {name}() is never called, so the test does not run")
            found.append((where, name, names[:-1]))
    return found


def check(root: pathlib.Path):
    failures = []
    wanted, designed = requirements(root), units(root, failures)
    found = tests(root, failures)
    tested = {}
    for where, function, names in found:
        for name in names:
            if name not in wanted and name not in designed:
                failures.append(f"{where}: its marker names {name}, which is neither a requirement nor a unit")
            tested.setdefault(name, []).append(pathlib.Path(where).name + (f": {function}()" if function else ""))
    for uid, fields in wanted.items():
        if uid not in tested:
            failures.append(f"{uid} ({fields.get('KIND', '?')}: {fields.get('TITLE', '')}) has no test")
    for unit, said in designed.items():
        if unit not in tested:
            failures.append(f"{unit} ({said['design']}) has no test")
    if NEEDS:
        needed = needs(root)
        if not needed:
            failures.append(f"{NEEDS} has no need: a requirement traces up to something")
        for need, said in needed.items():
            if not said["answers"]:
                failures.append(f"{need} ({said['title']}) is answered by no requirement")
            for uid in said["answers"]:
                if uid not in wanted:
                    failures.append(f"{need} is answered by {uid}, which is not a requirement")
        for uid in wanted:
            if needed and not any(uid in said["answers"] for said in needed.values()):
                failures.append(f"{uid} answers no need of {NEEDS}")
    return failures, wanted, designed, tested


def results(junit: str) -> dict:
    """Whether each test of a run passed, by its name, from a JUnit report's text."""
    found = {}
    for case in xml.etree.ElementTree.fromstring(junit).iter("testcase"):
        ran = case.get("status", "run") == "run"
        found[case.get("name", "")] = ran and case.find("failure") is None and case.find("error") is None
    return found


def result_of(tests_of: list, ran: dict) -> str:
    """passed, FAILED or not run, for the files of one requirement's tests."""
    verdicts = []
    for stem in sorted({test.split(".cpp")[0] for test in tests_of}):
        mine = [passed for name, passed in ran.items() if name == stem or name.startswith(stem + "_")]
        verdicts.append("not run" if not mine else "passed" if all(mine) else "FAILED")
    for verdict in ("FAILED", "not run", "passed"):
        if verdict in verdicts:
            return verdict
    return "not run"


def table(root: pathlib.Path, wanted: dict, designed: dict, tested: dict, ran: dict | None = None) -> str:
    given = parts(root)
    rows = ["| Requirement | Kind | Part | Unit | Test |", "|---|---|---|---|---|"]
    if ran is not None:
        rows = [rows[0] + " Result |", rows[1] + "---|"]
    for uid, fields in wanted.items():
        answering = [unit for unit, said in designed.items() if uid in said["answers"]]
        rows.append(
            f"| {uid} {fields.get('TITLE', '')} | {fields.get('KIND', '')} | {', '.join(sorted(set(given.get(uid, []))))} "
            f"| {', '.join(answering)} | {'; '.join(tested.get(uid, []))} |"
            + (f" {result_of(tested.get(uid, []), ran)} |" if ran is not None else "")
        )
    return "\n".join(rows)


def more_tables(root: pathlib.Path, designed: dict, tested: dict, ran: dict | None = None) -> str:
    """The needs with their requirements, and each part with its units and their tests."""
    rows = ["", "| Need | Answered by |", "|---|---|"]
    rows += [f"| {need} {said['title']} | {', '.join(said['answers'])} |" for need, said in needs(root).items()]
    rows += ["", "| Part | Unit | Test |" + (" Result |" if ran is not None else ""),
             "|---|---|---|" + ("---|" if ran is not None else "")]
    for part in sorted({said["part"] for said in designed.values()}):
        mine = [unit for unit, said in designed.items() if said["part"] == part]
        named = sorted({test for unit in mine for test in tested.get(unit, [])})
        rows.append(f"| {part} | {', '.join(mine)} | {'; '.join(named)} |"
                    + (f" {result_of(named, ran)} |" if ran is not None else ""))
    return "\n".join(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=REPO)
    parser.add_argument("--table", action="store_true", help="print the chain for each requirement, in Markdown")
    parser.add_argument("--tables", action="store_true",
                        help="print that table, the needs with their requirements, and each part with its tests")
    parser.add_argument("--results", type=pathlib.Path, metavar="JUNIT",
                        help="a run's report (ctest --output-junit): each row gains its result")
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    failures, wanted, designed, tested = check(root)
    ran = results(arguments.results.read_text(encoding="utf-8")) if arguments.results else None
    if ran is not None:
        for name in list(wanted) + list(designed):
            verdict = result_of(tested.get(name, []), ran) if name in tested else "passed"
            if verdict != "passed":
                failures.append(f"{name}: a test of it {'failed' if verdict == 'FAILED' else 'was not in the run'}")
    if arguments.table or arguments.tables:
        print(table(root, wanted, designed, tested, ran))
    if arguments.tables:
        print(more_tables(root, designed, tested, ran))
    for failure in failures:
        print(f"check_trace: {failure}")
    count = len({test for names in tested.values() for test in names})
    print(f"check_trace: {len(wanted)} requirements, {len(designed)} units, {count} tests, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
