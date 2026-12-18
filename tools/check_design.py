#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""A detailed design: its shape, its units against the model, and its numbers against its cells.

    tools/check_design.py [--root DIR] [--write] [FILE ...]
    tools/check_design.py --printed-by PROGRAM FILE

A design is a Markdown file under `example/design/`. Its numbers come from a model written in
it: each fenced `python` block is a cell, the cells of a file run in order in one namespace, and
what a cell prints stands in the `output` block that follows it. The check fails when

1. a second-level heading is missing or out of order (SECTIONS below), so every design is read
   the same way;
2. a unit is malformed: each is an anchor `<a id="MON-U01"></a>`, a heading that ends in the
   same ID in parentheses, and a list with `Part:`, `Where:` and `Answers:` among its items;
3. a unit and the architecture model disagree: its part is not a `part def` of the model, a
   file under `Where:` is not one the part owns, or the requirements a part's units answer are
   not exactly those the model says the part satisfies;
4. a cell does not open with `# @design(UNIT, ...)` naming units of this design, or a unit has
   no cell: a number with no unit, or a unit with no number, is not a design;
5. a cell fails (ending the interpreter is a failure too), or prints anything other than the
   `output` block under it, or an `output` block stands anywhere but directly under a cell: a
   block no cell prints is a number nobody made. `--write` runs the cells and writes the
   blocks, which is how a design's numbers are made in the first place;
6. the cells of one design are more than CELL_LINES lines: a listing is reviewed too.
7. two designs declare the same unit.

`--printed-by` holds the code to a design. PROGRAM is a test built from the code that prints
what the design's cells print; it is run, and the check fails when it fails, prints nothing, or
prints a line that is not a line of an output block of FILE. The cells themselves are not run.

The cells are plain Python and the tool runs them itself, so there is no notebook format and
no kernel, and a cell may import only what the reader's Python has. A cell must print the same
text on every run and host: integers, or floats it rounds itself.
"""
import argparse
import contextlib
import io
import pathlib
import re
import sys
import traceback

REPO = pathlib.Path(__file__).resolve().parent.parent
# Yours to change: where the designs and the model file are.
DESIGNS = "example/design"
MODEL = "example/model/monitor.sysml"

SECTIONS = [
    "Where it sits",
    "The units",
    "The design and why",
    "What the model measures",
    "Its limits",
    "What is open",
]
CELL_LINES = 200
CELLS = {}  # what main() prints: each design's lines of cells
UNIT_ID = r"[A-Z]+-U\d+"
REQUIREMENT_ID = r"[A-Z]+-\d+"


def blocks(text: str):
    """Each fenced block as (language, first line, last line, body); lines count from 0."""
    lines, found, start, fence, language = text.split("\n"), [], None, None, None
    for number, line in enumerate(lines):
        mark = re.match(r"(```+)\s*(\S*)\s*$", line)
        if start is None and mark:
            start, fence, language = number, mark.group(1), mark.group(2)
        elif start is not None and mark and mark.group(1) == fence and not mark.group(2):
            found.append((language, start, number, "\n".join(lines[start + 1:number])))
            start = None
    return found, start is not None


def model_parts(text: str):
    """What the model says of each part: the files it owns and the requirements it satisfies."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    owns, usage, satisfies = {}, {}, {}
    for match in re.finditer(r"part def (\w+)\s*\{", text):
        depth, end = 1, match.end()
        while depth and end < len(text):
            depth += {"{": 1, "}": -1}.get(text[end], 0)
            end += 1
        body = text[match.end():end]
        paths = re.search(r"@Owns\s*\{\s*paths\s*=\s*([^;]*);", body)
        owns[match.group(1)] = set(re.findall(r'"([^"]+)"', paths.group(1))) if paths else set()
        satisfies.setdefault(match.group(1), set())
    for name, kind in re.findall(r"\bpart (\w+)\s*:\s*(\w+)\s*[;{]", text):
        usage[name] = kind
    for requirement, name in re.findall(r"satisfy '([^']+)' by (\w+)\s*;", text):
        if usage.get(name) in satisfies:
            satisfies[usage[name]].add(requirement)
    return owns, satisfies


def units_of(text: str, failures: list):
    """The units of a design, each {id, part, where, answers}."""
    found = {}
    lines = text.split("\n")
    for number, line in enumerate(lines):
        anchor = re.fullmatch(rf'<a id="({UNIT_ID})"></a>', line.strip())
        if not anchor:
            continue
        unit = anchor.group(1)
        if unit in found:
            failures.append(f"unit {unit} is declared twice")
            continue
        heading = lines[number + 1] if number + 1 < len(lines) else ""
        if not re.fullmatch(rf"###\s+.*\({re.escape(unit)}\)", heading.strip()):
            failures.append(f"unit {unit}: the line under its anchor is not a '### Name ({unit})' heading")
        items, at = {}, number + 2
        while at < len(lines) and not lines[at].startswith(("#", "<a id=")):
            item = re.match(r"- (\w[\w ]*):\s*(.*)", lines[at])
            if item:
                key = item.group(1)
                items[key] = item.group(2)
            elif items and lines[at].startswith("  "):
                items[key] += " " + lines[at].strip()
            at += 1
        for key in ("Part", "Where", "Answers"):
            if key not in items:
                failures.append(f"unit {unit} has no '- {key}:' item")
        found[unit] = {
            "part": items.get("Part", "").strip("`. "),
            "where": set(re.findall(r"`([^`]+)`", items.get("Where", ""))),
            "answers": set(re.findall(REQUIREMENT_ID, items.get("Answers", ""))) - {unit},
        }
    return found


def run_cells(cells, name: str):
    """Run the cells in one namespace; what each printed, or the failure that stopped them."""
    namespace, printed = {"__name__": "design"}, []
    for index, (_, start, _, body) in enumerate(cells):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                exec(compile(body, f"{name}:cell {index + 1} (line {start + 2})", "exec"), namespace)
        except (Exception, SystemExit):  # a cell may fail in any way, and each is the design's defect
            return printed, f"cell {index + 1} (line {start + 2}) failed:\n{traceback.format_exc(limit=-2)}"
        printed.append(out.getvalue().rstrip("\n"))
    return printed, None


def check(path: pathlib.Path, root: pathlib.Path, write: bool):
    failures = []
    text = path.read_text(encoding="utf-8")
    found, open_fence = blocks(text)
    if open_fence:
        return ["a fenced block is never closed"]

    headings = [m.group(1).strip() for m in re.finditer(r"^## (.+)$", strip_blocks(text, found), re.M)]
    numbered = [re.sub(r"^\d+\.\s*", "", heading) for heading in headings]
    if numbered != SECTIONS:
        failures.append(f"its sections are {numbered}, not {SECTIONS}")

    units = units_of(strip_blocks(text, found), failures)
    if not units:
        failures.append("it declares no unit")
    owns, satisfies = model_parts((root / MODEL).read_text(encoding="utf-8"))
    answered = {}
    for unit, said in units.items():
        if said["part"] not in owns:
            failures.append(f"unit {unit}: '{said['part']}' is not a part def of {MODEL}")
            continue
        for file in sorted(said["where"] - owns[said["part"]]):
            failures.append(f"unit {unit}: {file} is not a file the model's {said['part']} owns")
        if not said["where"]:
            failures.append(f"unit {unit} names no file under 'Where:'")
        answered.setdefault(said["part"], set()).update(said["answers"])
    for part, requirements in answered.items():
        for requirement in sorted(requirements - satisfies[part]):
            failures.append(f"a unit of {part} answers {requirement}, which the model does not give that part")
        for requirement in sorted(satisfies[part] - requirements):
            failures.append(f"the model's {part} satisfies {requirement}, which no unit of it answers")

    cells = [block for block in found if block[0] == "python"]
    tagged = set()
    for index, (_, start, _, body) in enumerate(cells):
        tag = re.match(r"# @design\(([^)]*)\)\s*$", body.split("\n")[0])
        names = [name.strip() for name in tag.group(1).split(",")] if tag else []
        if not names or names == [""]:
            failures.append(f"cell {index + 1} (line {start + 2}) does not open with '# @design(UNIT, ...)'")
        for name in names:
            if name and name not in units:
                failures.append(f"cell {index + 1} (line {start + 2}) names {name}, which is not a unit here")
            tagged.add(name)
    for unit in sorted(set(units) - tagged):
        failures.append(f"unit {unit} has no cell")
    count = sum(len(body.split("\n")) for _, _, _, body in cells)
    CELLS[path.name] = count
    if count > CELL_LINES:
        failures.append(f"its cells are {count} lines, over the {CELL_LINES} one sitting reads")

    printed, failure = run_cells(cells, path.name)
    if failure:
        return failures + [failure]
    lines, edits, owned = text.split("\n"), [], set()
    for index, ((_, start, end, _), out) in enumerate(zip(cells, printed)):
        after = next((b for b in found if b[1] > end), None)
        between = "\n".join(lines[end + 1:after[1]]).strip() if after else "x"
        has = after is not None and after[0] == "output" and not between
        if has:
            owned.add(after[1])
        if write:
            if has:
                edits.append((end + 1, after[2] + 1, ["", "```output", *out.split("\n"), "```"] if out else []))
            elif out:
                edits.append((end + 1, end + 1, ["", "```output", *out.split("\n"), "```"]))
        elif out and not has:
            failures.append(f"cell {index + 1} (line {start + 2}) prints, and no output block follows it")
        elif has and after[3].rstrip("\n") != out:
            failures.append(
                f"cell {index + 1} (line {start + 2}) does not print its output block:\n"
                + first_difference(after[3].rstrip("\n"), out)
            )
    for language, start, _, _ in found:
        if language == "output" and start not in owned:
            failures.append(f"the output block at line {start + 1} is not directly under a python cell,"
                            " so nothing prints it")
    if write and edits:
        for first, last, new in reversed(edits):
            lines[first:last] = new
        path.write_text("\n".join(lines), encoding="utf-8")
    return failures


def strip_blocks(text: str, found) -> str:
    lines = text.split("\n")
    for _, start, end, _ in found:
        for number in range(start, end + 1):
            lines[number] = ""
    return "\n".join(lines)


def first_difference(committed: str, printed: str) -> str:
    old, new = committed.split("\n"), printed.split("\n")
    for number in range(max(len(old), len(new))):
        a = old[number] if number < len(old) else "(nothing)"
        b = new[number] if number < len(new) else "(nothing)"
        if a != b:
            return f"    line {number + 1}, committed: {a}\n    line {number + 1}, printed:   {b}"
    return ""


def printed_by(program: str, path: pathlib.Path) -> list:
    import subprocess

    found, _ = blocks(path.read_text(encoding="utf-8"))
    design = {line for language, _, _, body in found if language == "output" for line in body.split("\n")}
    ran = subprocess.run([program], capture_output=True, text=True, check=False)
    lines = ran.stdout.rstrip("\n").split("\n") if ran.stdout.strip() else []
    failures = [f"{program} printed a line that is not the design's: {line}" for line in lines if line not in design]
    if ran.returncode != 0:
        failures.append(f"{program} failed, with exit status {ran.returncode}")
    if not lines:
        failures.append(f"{program} printed nothing")
    if not failures:
        print(f"check_design: {len(lines)} lines printed by the code, each a line of {path.name}; "
              f"{len(design - set(lines))} of the design's lines are the model's alone")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=pathlib.Path, default=REPO)
    parser.add_argument("--write", action="store_true", help="run the cells and write their output blocks")
    parser.add_argument("--printed-by", metavar="PROGRAM", help="hold a test's output to one design")
    parser.add_argument("files", nargs="*", type=pathlib.Path)
    arguments = parser.parse_args()
    root = arguments.root.resolve()
    if arguments.printed_by:
        if len(arguments.files) != 1:
            parser.error("--printed-by takes one design")
        failures = printed_by(arguments.printed_by, arguments.files[0])
        for failure in failures:
            print(f"{arguments.files[0]}: {failure}")
        return 1 if failures else 0
    files = arguments.files or sorted(p for p in (root / DESIGNS).glob("*.md") if p.name != "README.md")
    if not files:
        print(f"check_design: no design under {DESIGNS}/")
        return 1
    total, declared = 0, {}
    for path in files:
        failures = check(path, root, arguments.write)
        for unit in re.findall(rf'<a id="({UNIT_ID})"></a>', path.read_text(encoding="utf-8")):
            if declared.setdefault(unit, path) != path:
                failures.append(f"unit {unit} is also a unit of {declared[unit].name}")
        total += len(failures)
        for failure in failures:
            print(f"{path.relative_to(root) if path.is_relative_to(root) else path}: {failure}")
        if path.name in CELLS:
            print(f"check_design: {path.name}: its cells are {CELLS[path.name]} of {CELL_LINES} lines")
    print(f"check_design: {len(files)} designs, {total} failures")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
