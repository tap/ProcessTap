#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""The quick start, run: the book's appendix C on a repository that is not this one.

    tools/tests/quick_start.py [--keep DIR]

It makes an empty git repository, copies `starter/` and `tools/` into it, changes the block
marked "Yours to change" at the head of each tool as the appendix says (CHANGES below is every
edit), and runs each step's check. Then it seeds three defects the checks exist for and expects
each to fail. It needs what the checks need: the SysML validator (PROCESSTAP_OPENSYSML), CMake
and a C++ compiler, and StrictDoc if PROCESSTAP_STRICTDOC names it (skipped, and said, if not).
"""
import argparse
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parent.parent.parent
# Every edit a reader with the starter's layout makes. Each is a line of a tool's marked block.
CHANGES = {
    "check_model.py": {"MODEL": '"model"', "DOCUMENTS": '"requirements"', "GENERATED": '"model/requirements.sysml"',
                       "OWNED_ROOTS": '("include/", "src/")', "INCLUDE_ROOTS": '("include",)',
                       "TOP": '"Gauge"', "PACKAGE": '"GaugeRequirements"'},
    "check_design.py": {"DESIGNS": '"design"', "MODEL": '"model/gauge.sysml"'},
    "check_trace.py": {"REQUIREMENTS": '"requirements"', "DESIGNS": '"design"', "MODEL": '"model/gauge.sysml"',
                       "TESTS": '"tests"', "BUILD": '"CMakeLists.txt"', "NEEDS": '"needs.md"'},
    "check_decisions.py": {"REQUIREMENTS": '"requirements"', "DECISIONS": '"decisions.md"'},
    "check_baseline.py": {"BASELINES": '"baselines"', "DECISIONS": '"decisions.md"',
                          "ITEMS": '["requirements", "needs.md", "model", "design", "include", "tests", "CMakeLists.txt", '
                                   '"decisions.md", "tools", "budgets.toml", ".github/workflows"]'},
    "check_banners.py": {"HOLDERS": '("Timothy Place", "A Reader")'},
}


def change(text: str, name: str, value: str) -> str:
    """One constant of the marked block, whether it is written on one line or several."""
    pattern = re.compile(rf"^{name} = (?:\[[^\]]*\]|\([^)]*\)|.*)$", re.M)
    if len(pattern.findall(text)) != 1:
        sys.exit(f"quick_start: {name} is not written once at a tool's head")
    return pattern.sub(lambda _: f"{name} = {value}", text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--keep", type=pathlib.Path, help="make the repository here and leave it")
    keep = parser.parse_args().keep
    holder = None if keep else tempfile.TemporaryDirectory()
    mine = keep.resolve() if keep else pathlib.Path(holder.name)
    shutil.copytree(REPO / "starter", mine, dirs_exist_ok=True)
    shutil.copytree(REPO / "tools", mine / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    for tool, values in CHANGES.items():
        path = mine / "tools" / tool
        text = path.read_text(encoding="utf-8")
        for name, value in values.items():
            text = change(text, name, value)
        path.write_text(text, encoding="utf-8")

    failures = []

    def run(what: str, *command: str, expect: int = 0, shows: str = "") -> str:
        ran = subprocess.run(command, cwd=mine, capture_output=True, text=True, check=False)
        out = ran.stdout + ran.stderr
        ok = (ran.returncode == 0) == (expect == 0) and shows in out
        print(f"quick_start: {'ok  ' if ok else 'FAIL'} {what}")
        if not ok:
            failures.append(what)
            print("    " + "\n    ".join(out.strip().split("\n")[-8:]))
        return out

    def git(*arguments: str) -> None:
        subprocess.run(["git", "-c", "user.name=A Reader", "-c", "user.email=reader@example.invalid",
                        "-c", "commit.gpgsign=false", *arguments], cwd=mine, capture_output=True, check=True)

    python, tools = sys.executable, "tools/"
    git("init", "-q")
    git("add", "-A")
    run("the tools' own tests pass with the constants changed", python, "-m", "unittest", "discover", "-s", "tools/tests")
    run("step 1: budgets", python, tools + "check_budgets.py")
    run("step 1: banners", python, tools + "check_banners.py")
    strictdoc = os.environ.get("PROCESSTAP_STRICTDOC")
    if strictdoc:
        run("step 2: the requirements export", strictdoc, "export", "--formats", "html", "--output-dir",
            str(mine / "build/requirements"), "requirements")
    else:
        print("quick_start: skip step 2's export: PROCESSTAP_STRICTDOC names no StrictDoc")
    run("step 3: the model", python, tools + "check_model.py")
    run("step 4: the design", python, tools + "check_design.py")
    run("step 5: the decisions, for a release", python, tools + "check_decisions.py", "--release")
    run("step 6: the build", "cmake", "-S", ".", "-B", "build")
    run("step 6: the build", "cmake", "--build", "build")
    run("step 6: the tests", "ctest", "--test-dir", "build", "--output-junit", str(mine / "build/results.xml"))
    run("step 6: the trace, with results", python, tools + "check_trace.py", "--table", "--results", "build/results.xml")
    (mine / ".gitignore").write_text("# Copyright 2026 A Reader\nbuild/\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "The gauge")
    run("step 8: a baseline is written", python, tools + "check_baseline.py", "--write", "0.1", "--results", "build/results.xml")
    with open(mine / "budgets.toml", "a", encoding="utf-8") as handle:
        handle.write('\n[[budget]]\nglob = "baselines/*.md"\nwords = 700\nwhy = "a record, read at a glance"\n')
    git("add", "-A")
    git("commit", "-q", "--allow-empty", "-m", "Baseline 0.1")
    run("step 8: the baseline is its commit", python, tools + "check_baseline.py")
    run("step 1 again, on everything: budgets", python, tools + "check_budgets.py")
    run("step 1 again, on everything: banners", python, tools + "check_banners.py")

    (mine / "include/gauge/stray.h").write_text("// Copyright 2026 A Reader\n", encoding="utf-8")
    git("add", "-A")
    run("seeded: a header no part owns fails the model check", python, tools + "check_model.py",
        expect=1, shows="include/gauge/stray.h: no part owns it")
    git("rm", "-q", "-f", "include/gauge/stray.h")
    scale = mine / "include/gauge/scale.h"
    scale.write_text(scale.read_text(encoding="utf-8").replace("count * 200U", "count * 199U"), encoding="utf-8")
    run("seeded: the build", "cmake", "--build", "build")
    run("seeded: a number in the code that is not the design's fails the tests", "ctest", "--test-dir", "build",
        "--output-on-failure", expect=1, shows="scale_numbers_are_the_designs")
    git("checkout", "-q", "include/gauge/scale.h")
    sdoc = mine / "requirements/gauge.sdoc"
    sdoc.write_text(sdoc.read_text(encoding="utf-8").replace("within 0.5 of", "within 0.7 of"), encoding="utf-8")
    run("seeded: an accepted requirement that was edited fails the decisions check", python,
        tools + "check_decisions.py", expect=1, shows="GAU-001 is Accepted, and its WHEN, THEN or KIND is not what")
    git("checkout", "-q", ".")  # what --keep leaves is the tree that passed, not the last seed
    print(f"quick_start: {len(failures)} failures" + (f", in {mine}" if keep else ""))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
