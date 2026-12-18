# Copyright 2026 Timothy Place
"""The checks' own battery: each is shown to fail on the defect it is there for.

    python3 -m unittest discover -s tools/tests
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
TOOLS = pathlib.Path(__file__).resolve().parent.parent

import check_banners  # noqa: E402
import check_baseline  # noqa: E402
import check_book  # noqa: E402
import check_budgets  # noqa: E402
import check_decisions  # noqa: E402
import check_design  # noqa: E402
import check_figures  # noqa: E402
import check_model  # noqa: E402
import check_no_heap  # noqa: E402
import check_plan  # noqa: E402
import check_trace  # noqa: E402
import check_drawings  # noqa: E402

# The tests build trees of their own, so they pin the paths and names the tools read: a reader
# who changes the block at a tool's head changes nothing here.
check_design.DESIGNS, check_design.MODEL = "example/design", "example/model/monitor.sysml"
check_trace.REQUIREMENTS, check_trace.DESIGNS = "example/requirements", "example/design"
check_trace.MODEL, check_trace.TESTS = "example/model/monitor.sysml", "example/tests"
check_trace.BUILD = "example/CMakeLists.txt"
check_trace.NEEDS = ""  # the tests of needs set it; the others are of the trace below the requirements
check_decisions.REQUIREMENTS, check_decisions.DECISIONS = "example/requirements", "example/decisions.md"
check_plan.PLAN, check_plan.WORKFLOW = "example/plan.md", ".github/workflows/gates.yml"
check_model.OWNED_ROOTS, check_model.INCLUDE_ROOTS = ("example/include/", "example/src/"), ("example/include",)


class Tree(unittest.TestCase):
    def setUp(self):
        self.holder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.holder.name)

    def tearDown(self):
        self.holder.cleanup()

    def write(self, name: str, text: str) -> str:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return name


class Budgets(Tree):
    TABLE = {"cover": ["**/*.md"],
             "budget": [{"glob": "book/[0-9]*.md", "words": 5, "why": "short"},
                        {"glob": "**/README.md", "words": 3}]}

    def run_check(self, files, table=None):
        return check_budgets.check(self.root, table or self.TABLE, files)

    def test_a_file_within_its_budget_passes_and_is_measured(self):
        files = [self.write("book/01-a.md", "one two three four five"),
                 self.write("README.md", "one two three")]
        failures, measured = self.run_check(files)
        self.assertEqual(failures, [])
        self.assertEqual(measured, ["book/01-a.md: 5 of 5 words", "README.md: 3 of 3 words"])

    def test_one_word_over_fails_with_the_reason(self):
        files = [self.write("book/01-a.md", "one two three four five six"),
                 self.write("README.md", "one")]
        failures, _ = self.run_check(files)
        self.assertEqual(failures, ["book/01-a.md: 6 words, above its budget of 5 (short)"])

    def test_a_covered_file_with_no_budget_fails(self):
        files = [self.write("book/01-a.md", "one"), self.write("README.md", "one"),
                 self.write("docs/long.md", "word " * 9000)]
        failures, _ = self.run_check(files)
        self.assertEqual(failures, ["docs/long.md: no budget names it"])

    def test_a_file_outside_the_cover_is_left_alone(self):
        files = [self.write("book/01-a.md", "one"), self.write("README.md", "one"),
                 self.write("src/a.c", "word " * 9000)]
        self.assertEqual(self.run_check(files)[0], [])

    def test_a_budget_that_matches_nothing_fails(self):
        failures, _ = self.run_check([self.write("README.md", "one")])
        self.assertEqual(failures, ["budget 'book/[0-9]*.md' matches no file"])

    def test_no_budget_at_all_fails(self):
        self.assertEqual(len(self.run_check([], {"cover": ["**/*.md"]})[0]), 1)

    def test_a_budget_without_a_count_fails(self):
        table = {"budget": [{"glob": "*.md"}]}
        self.assertEqual(len(self.run_check([self.write("README.md", "one")], table)[0]), 1)

    def test_the_first_matching_budget_is_the_files(self):
        table = {"budget": [{"glob": "docs/README.md", "words": 1},
                            {"glob": "**/README.md", "words": 9}]}
        files = [self.write("docs/README.md", "one two"), self.write("README.md", "one two")]
        failures, _ = self.run_check(files, table)
        self.assertEqual(failures, ["docs/README.md: 2 words, above its budget of 1"
                                    " (no reason stated)"])

    def test_code_comments_and_punctuation_are_not_words(self):
        text = "<!-- a banner\nof two lines -->\none two - |---|\n```sh\nmany words here\n```\nthree"
        self.assertEqual(check_budgets.words(check_budgets.prose(text)[0]), 3)

    def test_a_longer_fence_holds_a_shorter_one(self):
        text = "one\n````md\n```\nstill code\n```\n````\ntwo"
        self.assertEqual(check_budgets.words(check_budgets.prose(text)[0]), 2)

    def test_a_line_that_starts_with_backticks_is_prose_and_does_not_stop_the_count(self):
        text = "one\n```--release``` is a mode.\ntwo three four five six\n"
        failures, measured = self.run_check([self.write("book/01-a.md", text)])
        self.assertEqual(measured, ["book/01-a.md: 10 of 5 words"])
        self.assertIn("book/01-a.md: 10 words, above its budget of 5", failures[0])

    def test_a_fence_left_open_fails(self):
        failures, _ = self.run_check([self.write("book/01-a.md", "one\n```sh\ntwo\n")])
        self.assertEqual(failures[0], "book/01-a.md: a fenced block is never closed, so what follows it"
                                      " is not counted")

    def test_a_file_that_is_not_markdown_is_counted_whole(self):
        table = {"budget": [{"glob": "*.sdoc", "words": 3}]}
        failures, measured = self.run_check([self.write("a.sdoc", "one\n```\ntwo three four\n")], table)
        self.assertEqual(measured, ["a.sdoc: 4 of 3 words"])
        self.assertEqual(len(failures), 1)

    def test_a_star_stays_inside_one_folder(self):
        self.assertTrue(check_budgets.glob_regex("book/*.md").match("book/a.md"))
        self.assertFalse(check_budgets.glob_regex("book/*.md").match("book/x/a.md"))
        self.assertTrue(check_budgets.glob_regex("**/README.md").match("README.md"))
        self.assertTrue(check_budgets.glob_regex("**/README.md").match("a/b/README.md"))
        self.assertFalse(check_budgets.glob_regex("**/README.md").match("a/NOTREADME.md"))


class Banners(Tree):
    def run_check(self, files):
        return check_banners.check(self.root, files, "Timothy Place")

    def test_each_languages_banner_passes(self):
        files = [self.write("a.md", "<!-- Copyright 2026 Timothy Place -->\n\n# A\n"),
                 self.write("a.py", "#!/usr/bin/env python3\n# Copyright 2026 Timothy Place\n"),
                 self.write("a.h", "/// @file\n//\n// Copyright 2026 Timothy Place\n"),
                 self.write("a.c", "// Copyright 2027 Timothy Place\n"),
                 self.write("CMakeLists.txt", "# Copyright 2026 Timothy Place\n"),
                 self.write("a.yml", "# Copyright 2026 Timothy Place\n")]
        self.assertEqual(self.run_check(files), ([], []))

    def test_a_missing_banner_fails(self):
        failures, _ = self.run_check([self.write("a.md", "# A\n")])
        self.assertEqual(len(failures), 1)
        self.assertIn("a.md: no '<!-- Copyright <year> Timothy Place -->'", failures[0])

    def test_a_banner_below_the_third_line_fails(self):
        text = "#\n#\n#\n# Copyright 2026 Timothy Place\n"
        self.assertEqual(len(self.run_check([self.write("a.py", text)])[0]), 1)

    def test_another_holder_or_another_languages_comment_fails(self):
        files = [self.write("a.py", "# Copyright 2026 Someone Else\n"),
                 self.write("b.py", "// Copyright 2026 Timothy Place\n"),
                 self.write("c.py", "# Copyright 2026 Timothy Place and others\n")]
        self.assertEqual(len(self.run_check(files)[0]), 3)

    def test_a_licence_file_fails(self):
        for name in ("LICENSE", "LICENCE.md", "COPYING", "docs/license.txt", "LICENSE-MIT", "COPYING_LGPL"):
            failures, _ = self.run_check([self.write(name, "text\n")])
            self.assertEqual(failures, [f"{name}: a licence file, and no licence is chosen"])

    def test_a_licence_identifier_fails(self):
        text = "# Copyright 2026 Timothy Place\n# SPDX-" + "License-Identifier: MIT\n"
        failures, _ = self.run_check([self.write("a.py", text)])
        self.assertEqual(failures,
                         ["a.py: carries a licence identifier, and no licence is chosen"])

    def test_an_identifier_in_lower_case_or_in_a_file_of_an_unknown_kind_fails(self):
        lower = "# Copyright 2026 Timothy Place\n# spdx-" + "license-identifier: MIT\n"
        failures, unread = self.run_check([self.write("a.py", lower),
                                           self.write("a.sdoc", "LICENSE: SPDX-" + "License-Identifier: MIT\n")])
        self.assertEqual(failures, ["a.py: carries a licence identifier, and no licence is chosen",
                                    "a.sdoc: carries a licence identifier, and no licence is chosen"])
        self.assertEqual(unread, ["a.sdoc"])

    def test_a_kind_it_does_not_know_is_listed_not_passed(self):
        self.assertEqual(self.run_check([self.write("a.png", "x")]), ([], ["a.png"]))


class Book(unittest.TestCase):
    def test_a_chapter_the_table_leaves_out_fails(self):
        named = check_book.toc_files("project:\n  toc:\n    - file: 01-a.md\n")
        self.assertEqual(named, ["01-a.md"])
        self.assertEqual(check_book.check_toc(["01-a.md"], named, {"01-a.md", "myst.yml"}), [])
        self.assertEqual(check_book.check_toc(["01-a.md", "02-b.md"], named, {"01-a.md", "02-b.md"}),
                         ["02-b.md: a chapter the table of contents does not name"])

    def test_a_file_line_outside_the_table_of_contents_is_not_in_it(self):
        config = "project:\n  description: >-\n    - file: 02-b.md\n  toc:\n    - file: 01-a.md\n  other:\n    - file: 03-c.md\n"
        self.assertEqual(check_book.toc_files(config), ["01-a.md"])

    def test_a_table_entry_with_no_file_or_named_twice_fails(self):
        self.assertEqual(check_book.check_toc([], ["09-z.md"], set()),
                         ["09-z.md: named in the table of contents and not there"])
        self.assertEqual(check_book.check_toc(["01-a.md"], ["01-a.md", "01-a.md"], {"01-a.md"}),
                         ["01-a.md: named 2 times in the table of contents"])

    def test_a_link_to_a_file_that_is_not_tracked_fails(self):
        tracked = {"book/01-a.md", "book/02-b.md", "docs/statement.md"}
        good = ("[b](02-b.md) [s](../docs/statement.md#plan) [w](https://example.org/x.md)"
                " [here](#anchor) `[code](no.md)`\n```\n[fenced](no.md)\n```\n")
        self.assertEqual(check_book.check_links("book/01-a.md", good, tracked), [])
        self.assertEqual(check_book.check_links("book/01-a.md", "a\n[x](03-c.md)", tracked),
                         ["book/01-a.md:2: links to 03-c.md, which is not a tracked file"])
        self.assertEqual(len(check_book.check_links("book/01-a.md", "[x](../../out.md)", tracked)), 1)

    def test_a_warning_an_error_or_a_failed_exit_fails_the_build(self):
        one = "Built 01-a.md in 28 ms.\nExported MD in 9 ms\n"
        self.assertEqual(check_book.check_build(0, one, 1), [])
        self.assertEqual(len(check_book.check_build(0, one + "\u26a0\ufe0f  01-a.md No target for x", 1)), 1)
        self.assertEqual(len(check_book.check_build(0, one + "\u26d4\ufe0f 01-a.md unknown role: x", 1)), 1)
        self.assertEqual(check_book.check_build(3, one, 1), ["myst build exited with 3"])
        self.assertEqual(check_book.check_build(0, one, 2), ["myst exported 1 of 2 chapters"])


class Model(unittest.TestCase):
    """Checks 2 to 5 on facts given by hand; check 1 and the reader run in CI on the model."""

    def facts(self, owns, planned=(), dependencies=(), satisfied=None, used=None):
        facts = check_model.Facts([])
        facts.owns = dict(owns)
        facts.planned = set(planned)
        facts.dependencies = sorted(dependencies)
        facts.used = set(owns) if used is None else set(used)
        facts.satisfied = {"R-1": {"A"}} if satisfied is None else satisfied
        return facts

    def run_check(self, facts, tracked, edges=()):
        return check_model.check(facts, set(tracked), ["R-1"], set(edges), top="Top")

    def test_a_written_tree_that_agrees_passes(self):
        facts = self.facts({"Top": ["example/include/t.h"], "A": ["example/include/a.h"]},
                           dependencies=[("Top", "A")])
        edges = [("example/include/t.h", "example/include/a.h")]
        self.assertEqual(self.run_check(facts, ["example/include/t.h", "example/include/a.h"], edges), [])

    def test_a_planned_part_needs_no_file_and_no_include(self):
        facts = self.facts({"Top": ["example/include/t.h"], "A": ["example/include/a.h"]},
                           planned=["Top", "A"], dependencies=[("Top", "A")])
        self.assertEqual(self.run_check(facts, []), [])

    def test_a_file_no_part_owns_or_two_own_fails(self):
        facts = self.facts({"A": ["example/include/a.h"], "B": ["example/include/a.h"]})
        failures = self.run_check(facts, ["example/include/a.h", "example/src/stray.c", "README.md"])
        self.assertEqual(failures, ["example/include/a.h: owned by A and by B",
                                    "example/src/stray.c: no part owns it"])

    def test_a_path_that_is_not_there_fails_unless_planned(self):
        facts = self.facts({"A": ["example/include/a.h"]})
        self.assertEqual(self.run_check(facts, []),
                         ["A: owns example/include/a.h, which is not a tracked file, and is not @Planned"])

    def test_a_planned_part_whose_file_is_written_fails(self):
        facts = self.facts({"A": ["example/include/a.h"]}, planned=["A"])
        self.assertEqual(self.run_check(facts, ["example/include/a.h"]),
                         ["A: is @Planned, and example/include/a.h is written"])

    def test_an_include_with_no_dependency_fails(self):
        facts = self.facts({"A": ["example/include/a.h"], "B": ["example/include/b.h"]})
        tracked = ["example/include/a.h", "example/include/b.h"]
        self.assertEqual(self.run_check(facts, tracked, [(tracked[0], tracked[1])]),
                         ["example/include/a.h includes example/include/b.h: no dependency from A to B"])

    def test_a_dependency_no_include_uses_fails_once_both_are_written(self):
        facts = self.facts({"A": ["example/include/a.h"], "B": ["example/include/b.h"]},
                           dependencies=[("A", "B")])
        self.assertEqual(self.run_check(facts, ["example/include/a.h", "example/include/b.h"]),
                         ["dependency from A to B: no file of A includes one of B"])

    def test_a_requirement_no_part_satisfies_and_a_satisfy_of_none_fail(self):
        facts = self.facts({"A": ["example/include/a.h"]}, satisfied={"R-9": {"A"}})
        self.assertEqual(self.run_check(facts, ["example/include/a.h"]),
                         ["R-1: no part satisfies it",
                          "a satisfy names R-9, which the document does not hold"])

    def test_a_part_with_files_that_nothing_uses_fails(self):
        facts = self.facts({"A": ["example/include/a.h"]}, used=[])
        self.assertEqual(self.run_check(facts, ["example/include/a.h"]),
                         ["A: owns files and is used nowhere under Top"])

    def test_the_requirements_package_is_written_from_the_document(self):
        found = check_model.requirements_of("UID: R-1\nTITLE: One\nKIND: Promise\n\nUID: R-2\nTITLE: Two\n")
        self.assertEqual(found, [("R-1", "One"), ("R-2", "Two")])
        self.assertIn("    requirement <'R-2'> 'Two';", check_model.requirements_sysml(found))

    def test_a_requirement_in_a_second_document_is_required_too(self):
        with tempfile.TemporaryDirectory() as folder:
            documents = pathlib.Path(folder) / check_model.DOCUMENTS
            documents.mkdir(parents=True)
            (documents / "a.sdoc").write_text("UID: R-1\nTITLE: One\n", encoding="utf-8")
            (documents / "b.sdoc").write_text("UID: R-2\nTITLE: Two\n", encoding="utf-8")
            self.assertEqual(check_model.required_of(pathlib.Path(folder)), [("R-1", "One"), ("R-2", "Two")])

    def test_a_quoted_include_is_read_and_an_angled_one_is_not(self):
        self.assertEqual(check_model.includes('#include "a/b.h"\n  # include "c.h"\n#include <d.h>\n'),
                         ["a/b.h", "c.h"])



class Design(Tree):
    MODEL = """package P {
    part def Filter { /* part def Ghost { */
        @Owns { paths = "example/include/filter.h"; }
    }
    part def Meter {
        @Owns { paths = ("example/include/meter.h", "example/include/reading.h"); }
    }
    part def Whole {
        part filter : Filter;
        part meter : Meter;
        satisfy 'MON-001' by meter;
        satisfy 'MON-002' by filter;
    }
}
"""
    GOOD = """# A design

## 1. Where it sits

## 2. The units

<a id="MON-U01"></a>
### The filter (MON-U01)
- Part: `Filter`
- Where: `example/include/filter.h`
- Answers: MON-002

<a id="MON-U02"></a>
### The meter (MON-U02)
- Part: `Meter`
- Where: `example/include/meter.h`,
  `example/include/reading.h`
- Answers: MON-001

## 3. The design and why

```python
# @design(MON-U01)
K = 3
print("K =", K)
```

```output
K = 3
```

```python
# @design(MON-U01, MON-U02)
TWICE = 2 * K
```

## 4. What the model measures

## 5. Its limits

## 6. What is open
"""

    def run_check(self, text, write=False):
        self.write(check_design.MODEL, self.MODEL)
        path = self.root / self.write("example/design/d.md", text)
        return check_design.check(path, self.root, write)

    def assert_fails(self, text, expected):
        failures = self.run_check(text)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn(expected, failures[0])

    def test_a_design_that_agrees_passes(self):
        self.assertEqual(self.run_check(self.GOOD), [])

    def test_a_section_missing_or_out_of_order_fails(self):
        self.assert_fails(self.GOOD.replace("## 5. Its limits\n", ""), "its sections are")

    def test_a_number_the_cells_do_not_print_fails(self):
        self.assert_fails(self.GOOD.replace("K = 3\n```", "K = 4\n```"), "does not print its output block")

    def test_a_cell_that_prints_with_no_output_block_fails(self):
        self.assert_fails(self.GOOD.replace("\n```output\nK = 3\n```\n", ""), "no output block follows")

    def test_a_cell_that_fails_is_a_failure(self):
        self.assert_fails(self.GOOD.replace("TWICE = 2 * K", "TWICE = 2 * J"), "NameError")

    def test_a_cell_that_ends_the_interpreter_is_a_failure(self):
        self.assert_fails(self.GOOD.replace("TWICE = 2 * K", "raise SystemExit"), "SystemExit")
        self.assert_fails(self.GOOD.replace("TWICE = 2 * K", "import sys; sys.exit(0)"), "SystemExit")

    def test_an_output_block_under_no_cell_fails(self):
        self.assert_fails(self.GOOD + "\nSome prose.\n\n```output\nK = 9\n```\n", "is not directly under a python cell")
        self.assert_fails(self.GOOD.replace("```python\n# @design(MON-U01)\nK = 3\nprint(\"K =\", K)",
                                            "```python\n# @design(MON-U01)\nK = 3\n```\n\n```py\nprint(\"K =\", K)"),
                          "is not directly under a python cell")

    def test_a_cell_with_no_unit_or_an_unknown_one_fails(self):
        self.assert_fails(self.GOOD.replace("# @design(MON-U01)\n", "# the constant\n"), "does not open with")
        self.assert_fails(self.GOOD.replace("@design(MON-U01)", "@design(MON-U01, MON-U09)"), "MON-U09")

    def test_a_unit_with_no_cell_fails(self):
        self.assert_fails(self.GOOD.replace("@design(MON-U01, MON-U02)", "@design(MON-U01)"), "MON-U02 has no cell")

    def test_a_unit_of_no_part_or_a_file_the_part_does_not_own_fails(self):
        self.assert_fails(self.GOOD.replace("- Part: `Filter`", "- Part: `Ghost`"), "not a part def")
        self.assert_fails(self.GOOD.replace("`example/include/filter.h`", "`example/include/meter.h`"), "owns")

    def test_the_units_answer_exactly_what_the_model_gives_their_part(self):
        self.assert_fails(self.GOOD.replace("- Answers: MON-002", "- Answers: MON-002, MON-003"),
                          "the model does not give")
        failures = self.run_check(self.GOOD.replace("- Answers: MON-001", "- Answers: none"))
        self.assertTrue(any("no unit of it answers" in f for f in failures), failures)

    def test_a_malformed_unit_fails(self):
        self.assert_fails(self.GOOD.replace("### The filter (MON-U01)", "### The filter"), "heading")
        failures = self.run_check(self.GOOD.replace("- Where: `example/include/filter.h`\n", ""))
        self.assertTrue(any("no '- Where:' item" in f for f in failures), failures)

    def test_cells_longer_than_one_sitting_fail(self):
        long = self.GOOD.replace("TWICE = 2 * K", "TWICE = 2 * K\n" + "TWICE += 1\n" * check_design.CELL_LINES)
        self.assert_fails(long, "lines, over")

    def test_a_unit_two_designs_declare_fails(self):
        import contextlib, io, unittest.mock
        self.write(check_design.MODEL, self.MODEL)
        self.write("example/design/a.md", self.GOOD)
        self.write("example/design/b.md", self.GOOD)
        out = io.StringIO()
        with unittest.mock.patch("sys.argv", ["check_design.py", "--root", str(self.root)]), \
                contextlib.redirect_stdout(out):
            self.assertEqual(check_design.main(), 1)
        self.assertIn("unit MON-U01 is also a unit of a.md", out.getvalue())

    def program(self, script):
        path = self.root / "program"
        path.write_text("#!/bin/sh\n" + script + "\n", encoding="utf-8")
        path.chmod(0o755)
        return str(path)

    def test_code_that_prints_the_designs_lines_passes(self):
        design = self.root / self.write("example/design/d.md", self.GOOD)
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_design.printed_by(self.program("echo 'K = 3'"), design), [])

    def test_code_that_prints_another_number_fails_or_nothing_fails(self):
        design = self.root / self.write("example/design/d.md", self.GOOD)
        self.assertIn("not the design's: K = 4", check_design.printed_by(self.program("echo 'K = 4'"), design)[0])
        self.assertIn("printed nothing", check_design.printed_by(self.program("true"), design)[0])
        self.assertIn("exit status 1", check_design.printed_by(self.program("echo 'K = 3'; exit 1"), design)[0])

    def test_write_makes_the_output_blocks_the_check_then_accepts(self):
        stale = self.GOOD.replace("K = 3\n```", "K = 4\n```").replace("TWICE = 2 * K", "print(2 * K)")
        self.assertEqual(self.run_check(stale, write=True), [])
        written = (self.root / "example/design/d.md").read_text(encoding="utf-8")
        self.assertIn("```output\nK = 3\n```", written)
        self.assertIn("```output\n6\n```", written)
        self.assertEqual(self.run_check(written), [])


class Trace(Tree):
    SDOC = """[DOCUMENT]
[REQUIREMENT]
UID: MON-001
TITLE: The scale
KIND: Promise
STATUS: Proposed

[REQUIREMENT]
UID: MON-002
TITLE: A limit
KIND: Limit
STATUS: Proposed
"""
    DESIGN = """## 2. The units

<a id="MON-U01"></a>
### The unit (MON-U01)
- Part: `Meter`
- Answers: MON-001, MON-002

## 3. The design and why
"""
    TEST = """// @relation(MON-001, MON-U01, scope=function)
void the_scale() {
}

// @relation(MON-002, scope=function)
static int a_limit(int x) {
    return x;
}

int main() {
    the_scale();
    return a_limit(0);
}
"""

    def run_check(self, test=None, build="add_executable(numbers tests/numbers.cpp)\n"):
        self.write("example/requirements/m.sdoc", self.SDOC)
        self.write("example/design/d.md", self.DESIGN)
        self.write("example/tests/numbers.cpp", self.TEST if test is None else test)
        self.write("example/CMakeLists.txt", build)
        return check_trace.check(self.root)[0]

    def assert_fails(self, expected, **changed):
        failures = self.run_check(**changed)
        self.assertEqual(len(failures), 1, failures)
        self.assertIn(expected, failures[0])

    def test_a_trace_that_is_whole_passes(self):
        self.assertEqual(self.run_check(), [])

    def test_a_requirement_or_a_limit_with_no_test_fails(self):
        self.assert_fails("MON-002 (Limit: A limit) has no test",
                          test=self.TEST.replace("// @relation(MON-002, scope=function)\n", ""))

    def test_a_unit_with_no_test_fails(self):
        self.assert_fails("MON-U01 (d.md) has no test", test=self.TEST.replace("MON-001, MON-U01,", "MON-001,"))

    def test_a_marker_that_names_nothing_known_fails(self):
        self.assert_fails("names MON-009, which is neither", test=self.TEST.replace("MON-001, MON-U01,", "MON-001, MON-U01, MON-009,"))

    def test_a_malformed_marker_or_one_not_above_a_function_fails(self):
        failures = self.run_check(test=self.TEST.replace("MON-002, scope=function", "MON-002"))
        self.assertTrue(any("not '// @relation" in f for f in failures), failures)
        failures = self.run_check(test=self.TEST.replace("static int a_limit(int x) {", "\nstatic int a_limit(int x) {"))
        self.assertTrue(any("does not start a function" in f for f in failures), failures)

    def test_a_test_that_is_never_called_or_never_built_fails(self):
        self.assert_fails("the_scale() is never called", test=self.TEST.replace("    the_scale();\n", ""))
        failures = self.run_check(build="add_executable(other tests/other.cpp)\n")
        self.assertEqual(len(failures), 2, failures)
        self.assertIn("does not name this file", failures[0])

    def test_a_call_in_a_comment_is_no_call(self):
        self.assert_fails("the_scale() is never called", test=self.TEST.replace("    the_scale();", "    // the_scale();"))
        self.assert_fails("the_scale() is never called", test=self.TEST.replace("    the_scale();", "    /* the_scale(); */"))

    def test_a_conditional_directive_in_a_test_file_fails(self):
        hidden = self.TEST.replace("    the_scale();\n", "#ifdef SLOW\n    the_scale();\n#endif\n")
        self.assert_fails("numbers.cpp:11: a conditional directive", test=hidden)

    def test_a_units_anchor_that_is_not_alone_on_its_line_fails(self):
        self.write("example/design/e.md", '<a id="MON-U02"></a> \n### Another (MON-U02)\n- Part: `Meter`\n- Answers: MON-001\n\n## 3\n')
        self.assert_fails("e.md:1: a unit's anchor is not alone on its line")

    def test_a_whole_file_can_be_a_test_if_the_build_names_it(self):
        whole = self.TEST.replace("// @relation(MON-002, scope=function)\n", "") + "// @relation(MON-002, scope=file)\n"
        self.assertEqual(self.run_check(test=whole), [])
        self.assertEqual(check_trace.check(self.root)[3]["MON-002"], ["numbers.cpp"])

    def test_the_table_shows_the_chain(self):
        self.write(check_trace.MODEL, "part def Meter { }\npart def Whole { part meter : Meter;\n satisfy 'MON-001' by meter; }")
        self.run_check()
        _, wanted, designed, tested = check_trace.check(self.root)
        row = check_trace.table(self.root, wanted, designed, tested).split("\n")[2]
        self.assertEqual(row, "| MON-001 The scale | Promise | Meter | MON-U01 | numbers.cpp: the_scale() |")

    def test_a_run_gives_each_row_its_result(self):
        def junit(*cases):
            return "<testsuite>" + "".join(
                f'<testcase name="{name}" status="run">{"" if passed else "<failure/>"}</testcase>'
                for name, passed in cases) + "</testsuite>"

        self.run_check()
        _, wanted, designed, tested = check_trace.check(self.root)
        good = check_trace.results(junit(("numbers", True), ("numbers_are_the_designs", True), ("other", False)))
        self.assertEqual(check_trace.result_of(tested["MON-001"], good), "passed")
        self.assertTrue(check_trace.table(self.root, wanted, designed, tested, good).split("\n")[2].endswith("| passed |"))
        bad = check_trace.results(junit(("numbers", True), ("numbers_are_the_designs", False)))
        self.assertEqual(check_trace.result_of(tested["MON-001"], bad), "FAILED")
        self.assertEqual(check_trace.result_of(tested["MON-001"], check_trace.results(junit(("other", True)))), "not run")
        skipped = check_trace.results('<testsuite><testcase name="numbers" status="notrun"/></testsuite>')
        self.assertEqual(check_trace.result_of(tested["MON-001"], skipped), "FAILED")


class Needs(Tree):
    SDOC = "[REQUIREMENT]\nUID: MON-001\nTITLE: One\n\n[REQUIREMENT]\nUID: MON-002\nTITLE: Two\n"
    NEEDS = "# Needs\n\n## STK-001 A level\n\nWords.\n\n- Answered by: MON-001, MON-002\n"

    def run_check(self, needs):
        self.write(check_trace.REQUIREMENTS + "/m.sdoc", self.SDOC)
        self.write(check_trace.TESTS + "/t.cpp", "// @relation(MON-001, MON-002, scope=file)\n")
        self.write(check_trace.BUILD, "add_executable(t tests/t.cpp)\n")
        if needs is not None:
            self.write("example/needs.md", needs)
        check_trace.NEEDS = "example/needs.md"
        try:
            return check_trace.check(self.root)[0], check_trace.more_tables(self.root, {}, {})
        finally:
            check_trace.NEEDS = ""

    def test_needs_that_the_requirements_answer_pass(self):
        failures, tables = self.run_check(self.NEEDS)
        self.assertEqual(failures, [])
        self.assertIn("| STK-001 A level | MON-001, MON-002 |", tables)

    def test_a_requirement_that_answers_no_need_fails(self):
        self.assertEqual(self.run_check(self.NEEDS.replace(", MON-002", ""))[0],
                         ["MON-002 answers no need of example/needs.md"])

    def test_a_need_answered_by_nothing_or_by_what_is_not_there_fails(self):
        more = self.NEEDS + "\n## STK-002 Another\n\n- Answered by: MON-009\n\n## STK-003 A third\n\nWords.\n"
        self.assertEqual(self.run_check(more)[0], ["STK-002 is answered by MON-009, which is not a requirement",
                                                   "STK-003 (A third) is answered by no requirement"])

    def test_no_page_of_needs_fails(self):
        self.assertEqual(self.run_check(None)[0], ["example/needs.md has no need: a requirement traces up to something"])


class Figures(Tree):
    """A figure the book quotes against the command that prints it."""

    def marks(self, text: str) -> list:
        return check_figures.check(text, self.root, {})[1]

    def test_a_figure_its_command_prints_passes(self):
        self.assertEqual(self.marks("% holds 1,495: echo 'a.md: 1495 of 1500' :: (\\d+) of\nIt stands at 1,495 words."), [])

    def test_a_stale_figure_fails_and_says_what_the_command_gives(self):
        found = self.marks("% holds 1,497: echo 'a.md: 1495 of 1500' :: (\\d+) of\nIt stands at 1,497 words.")
        self.assertEqual(len(found), 1)
        self.assertIn("gives 1,495", found[0])

    def test_matches_are_summed(self):
        self.assertEqual(self.marks("% holds 30: printf '10 a\\n20 b\\n' :: ^(\\d+) [ab]$\nThe two come to 30."), [])

    def test_a_mark_whose_passage_was_reworded_fails(self):
        found = self.marks("% holds 30: echo 30 :: (\\d+)\nThe two come to 31.")
        self.assertIn("is not written", found[0])

    def test_a_figure_inside_a_longer_number_is_not_the_figure(self):
        found = self.marks("% holds 30: echo 30 :: (\\d+)\nThe two come to 1,300 or 30.5 or 301.")
        self.assertIn("is not written", found[0])

    def test_a_figure_too_far_under_its_mark_fails(self):
        text = "% holds 30: echo 30 :: (\\d+)\n" + "a line\n" * check_figures.REACH + "30\n"
        self.assertIn("is not written", self.marks(text)[0])

    def test_a_command_that_prints_no_match_fails(self):
        found = self.marks("% holds 30: echo nothing :: (\\d+)\nIt is 30.")
        self.assertIn("printed nothing", found[0])

    def test_a_command_that_is_not_there_fails(self):
        found = self.marks("% holds 30: no_such_command_here :: ^(\\d+)$\nIt is 30.")
        self.assertIn("printed nothing", found[0])

    def test_a_mark_in_another_form_fails(self):
        self.assertIn("a mark is", self.marks("% holds 30 echo 30\nIt is 30.")[0])
        self.assertIn("groups", self.marks("% holds 30: echo 30 :: \\d+\nIt is 30.")[0])
        self.assertIn("whole number", self.marks("% holds thirty: echo 30 :: (\\d+)\nIt is thirty.")[0])

    def test_a_book_with_no_mark_fails(self):
        self.write("book/01.md", "Nothing is marked here.\n")
        ran = subprocess.run([sys.executable, str(TOOLS / "check_figures.py"), "--root", str(self.root)],
                             capture_output=True, text=True, check=False)
        self.assertEqual(ran.returncode, 1)
        self.assertIn("no figure is marked", ran.stdout)


@unittest.skipUnless(all((TOOLS.parent / name).is_dir() for name in ("example", "book")),
                     "the drawings are this book's, of its example: a copy of the tools alone has neither")
class Drawings(unittest.TestCase):
    """The book's drawings against the work products they are drawn from, in a copy of this tree."""

    def setUp(self):
        import shutil
        self.holder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.holder.name)
        for name in ("example", "tools", "book"):
            shutil.copytree(TOOLS.parent / name, self.root / name,
                            ignore=shutil.ignore_patterns("node_modules", "_build", "__pycache__"))
        shutil.copy(TOOLS.parent / "budgets.toml", self.root)
        self.run_it("--write")

    def tearDown(self):
        self.holder.cleanup()

    def run_it(self, *arguments):
        return subprocess.run([sys.executable, str(TOOLS / "check_drawings.py"), "--root", str(self.root), *arguments],
                              capture_output=True, text=True, check=False)

    def test_what_was_just_drawn_passes(self):
        self.assertEqual(self.run_it().returncode, 0)

    def test_drawing_twice_gives_the_same_text(self):
        first = (self.root / "book/figures/chain.svg").read_text()
        self.run_it("--write")
        self.assertEqual(first, (self.root / "book/figures/chain.svg").read_text())

    def test_a_need_that_changed_fails_its_drawing(self):
        page = self.root / "example/needs.md"
        page.write_text(page.read_text().replace("- Answered by: MON-008", "- Answered by: MON-008, MON-009"))
        ran = self.run_it()
        self.assertEqual(ran.returncode, 1)
        self.assertIn("needs.svg is not what its source draws today", ran.stdout)

    def test_a_message_added_to_the_model_fails_its_drawing(self):
        model = self.root / "example/model/monitor.sysml"
        model.write_text(model.read_text().replace("message take of Reading from mailbox to reader;",
                                                   "message take of Reading from mailbox to reader;\n        message peek of Count from queue to reader;"))
        ran = self.run_it()
        self.assertIn("threads.svg is not what its source draws today", ran.stdout)
        self.assertNotIn("parts.svg", ran.stdout)

    def test_every_drawing_is_well_formed(self):
        import xml.dom.minidom
        drawn = sorted((self.root / "book/figures").glob("*.svg"))
        self.assertEqual(len(drawn), 13)
        for path in drawn:
            xml.dom.minidom.parseString(path.read_text())

    def test_a_copied_figure_its_page_does_not_write_fails(self):
        source = self.root / "book/sources/catenae.toml"
        source.write_text(source.read_text().replace('"66,409"', '"66,410"'))
        ran = self.run_it()
        self.assertEqual(ran.returncode, 1)
        self.assertIn("says 66,410, and book/01-the-scarce-resource.md does not write it", ran.stdout)

    def test_a_question_added_to_the_briefs_fails_the_review_drawing(self):
        briefs = self.root / "tools/review_briefs.md"
        text = briefs.read_text()
        self.assertIn("\n4. ", text)
        briefs.write_text(text.replace("\n4. ", "\n4. Does anything else hold? ", 1))
        self.assertIn("review.svg is not what its source draws today", self.run_it().stdout)

    def test_a_drawing_edited_by_hand_fails(self):
        path = self.root / "book/figures/parts.svg"
        path.write_text(path.read_text().replace("Mailbox", "Postbox"))
        self.assertIn("parts.svg is not what its source draws today", self.run_it().stdout)

    def test_a_drawing_that_is_missing_and_one_that_is_not_the_tools_fail(self):
        (self.root / "book/figures/gates.svg").unlink()
        (self.root / "book/figures/by_hand.svg").write_text("<svg/>")
        ran = self.run_it()
        self.assertIn("gates.svg is not there", ran.stdout)
        self.assertIn("by_hand.svg: a figure this tool does not draw", ran.stdout)

    def test_a_drawing_no_page_shows_fails(self):
        for page in (self.root / "book").glob("*.md"):
            page.write_text(page.read_text().replace("figures/coverage.svg", "figures/gone.svg"))
        self.assertIn("coverage.svg: no page under", self.run_it().stdout)

    def test_a_range_of_requirements_is_counted_whole(self):
        self.assertEqual(check_drawings.uids_of("`STATUS: Accepted` on MON-001 to MON-003, and MON-007."),
                         ["MON-001", "MON-002", "MON-003", "MON-007"])


class Decisions(Tree):
    SDOC = """[DOCUMENT]
[REQUIREMENT]
UID: MON-001
TITLE: The scale
KIND: Promise
STATUS: Accepted
WHEN: A sine has run.
THEN: >>>
It reads
0 dB.
<<<
RATIONALE: Why.

[REQUIREMENT]
UID: MON-002
TITLE: A limit
KIND: Limit
STATUS: Proposed
WHEN: It is quiet.
THEN: It reads the floor.
RATIONALE: Why.
"""
    ENTRY = """# Decisions

## D-001 The scale
- Date: 2026-12-17
- Question: What was found,
  on two lines.
- Options: one; or another.
- Recommended: one.
- Decision: one.
- Changed: MON-001.
"""

    def run_check(self, sdoc=None, entry=None, accepts="MON-001", release=False):
        self.write(check_decisions.REQUIREMENTS + "/m.sdoc", sdoc or self.SDOC)
        prints = check_decisions.requirements(self.root)
        line = "- Accepts: " + ", ".join(f"{uid} {prints[uid]['print']}" for uid in accepts.split()) + "\n" if accepts else ""
        self.write(check_decisions.DECISIONS, (entry or self.ENTRY) + line)
        return check_decisions.check(self.root, release)[0]

    def test_each_part_is_shown_with_its_units_and_their_tests(self):
        designed = {"MON-U01": {"part": "Meter"}, "MON-U02": {"part": "Meter"}, "MON-U03": {"part": "Queue"}}
        tested = {"MON-U01": ["a.cpp: one()"], "MON-U02": ["a.cpp: one()", "b.cpp: two()"], "MON-U03": ["c.cpp"]}
        tables = check_trace.more_tables(self.root, designed, tested, {"a": True, "b": True, "c": False})
        self.assertIn("| Meter | MON-U01, MON-U02 | a.cpp: one(); b.cpp: two() | passed |", tables)
        self.assertIn("| Queue | MON-U03 | c.cpp | FAILED |", tables)

    def test_a_requirement_in_a_subfolder_is_read(self):
        self.write(check_decisions.REQUIREMENTS + "/later/n.sdoc", self.SDOC.replace("MON-00", "MON-01"))
        self.run_check()
        self.assertEqual(sorted(check_decisions.requirements(self.root)), ["MON-001", "MON-002", "MON-011", "MON-012"])
        self.assertEqual(sorted(check_trace.requirements(self.root)), ["MON-001", "MON-002", "MON-011", "MON-012"])

    def test_a_requirement_written_twice_or_with_no_uid_fails(self):
        twice = self.SDOC.replace("[DOCUMENT]\n", "[DOCUMENT]\n[REQUIREMENT]\nUID: MON-001\nSTATUS: Proposed\nTHEN: Other.\n\n")
        self.assertEqual(self.run_check(twice, accepts=""), ["MON-001: a requirement is written once, under a UID"])
        self.assertEqual(self.run_check(self.SDOC + "\n[REQUIREMENT]\nSTATUS: Proposed\n"),
                         ["A requirement with no UID: a requirement is written once, under a UID"])

    def test_an_accepted_requirement_with_its_decision_passes(self):
        self.assertEqual(self.run_check(), [])

    def test_accepted_with_no_decision_fails(self):
        self.assertEqual(self.run_check(accepts=""), ["MON-001 is Accepted and no decision accepts it"])

    def test_a_promise_changed_after_it_was_accepted_fails_and_a_rationale_does_not(self):
        self.run_check()
        accepted = (self.root / check_decisions.DECISIONS).read_text()
        self.write(check_decisions.REQUIREMENTS + "/m.sdoc", self.SDOC.replace("RATIONALE: Why.", "RATIONALE: Because.", 1))
        self.assertEqual(check_decisions.check(self.root)[0], [])
        self.write(check_decisions.REQUIREMENTS + "/m.sdoc", self.SDOC.replace("0 dB.", "1 dB."))
        self.write(check_decisions.DECISIONS, accepted)
        self.assertEqual(check_decisions.check(self.root)[0],
                         ["MON-001 is Accepted, and its WHEN, THEN or KIND is not what D-001 accepted"])

    def test_a_later_decision_accepts_the_new_text(self):
        self.run_check()
        changed = self.SDOC.replace("0 dB.", "1 dB.")
        self.write(check_decisions.REQUIREMENTS + "/m.sdoc", changed)
        new = check_decisions.requirements(self.root)["MON-001"]["print"]
        with open(self.root / check_decisions.DECISIONS, "a") as page:
            page.write(self.ENTRY.split("\n\n", 1)[1].replace("D-001", "D-002") + f"- Accepts: MON-001 {new}\n")
        self.assertEqual(check_decisions.check(self.root)[0], [])

    def test_a_malformed_entry_fails(self):
        self.assertEqual(len(self.run_check(entry=self.ENTRY.replace("- Recommended: one.\n", ""))), 1)
        self.assertEqual(len(self.run_check(entry=self.ENTRY.replace("2026-12-17", "yesterday"))), 1)
        self.assertEqual(len(self.run_check(entry=self.ENTRY.replace("D-001", "D-003"))), 1)
        self.assertEqual(len(self.run_check(entry=self.ENTRY.replace("## D-001 The scale", "## The scale"))), 2)  # and so MON-001 has no decision

    def test_accepting_what_is_not_a_requirement_fails(self):
        self.write(check_decisions.REQUIREMENTS + "/m.sdoc", self.SDOC)
        self.write(check_decisions.DECISIONS, self.ENTRY + "- Accepts: MON-009 00000000\n")
        self.assertIn("D-001: accepts MON-009, which is not a requirement", check_decisions.check(self.root)[0])

    def test_a_release_needs_every_requirement_accepted(self):
        self.assertEqual(self.run_check(release=True), ["MON-002 is Proposed: a release needs it Accepted"])


class NoHeap(unittest.TestCase):
    LISTING = """
archive.a[one.o]:
                 U memcpy
                 U _Znwm
0000000000000000 T defined_here
two.o:
                 U __stack_chk_fail
                 U memcpy
"""

    def test_the_undefined_symbols_are_read_once_each(self):
        self.assertEqual(check_no_heap.undefined(self.LISTING), ["_Znwm", "__stack_chk_fail", "memcpy"])

    def test_code_that_needs_only_plain_helpers_passes(self):
        self.assertEqual(check_no_heap.banned(["memcpy", "__stack_chk_fail", "__aeabi_ldivmod", "freeze", "_Znothing"]), [])

    def test_the_allocator_an_exception_and_type_information_are_refused(self):
        for symbol in ("malloc", "free", "_Znwm", "_Znaj", "_ZdlPv", "_ZdaPvm", "__cxa_throw", "__cxa_allocate_exception",
                       "__gxx_personality_v0", "_Unwind_Resume", "_ZTIi", "_ZTSN7monitor5meterE", "__dynamic_cast",
                       "__Znwm", "_malloc"):
            self.assertEqual(len(check_no_heap.banned([symbol])), 1, symbol)


class Plan(Tree):
    PLAN = """# The plan

## 1. Objectives

## 2. Who does what

## 3. The order of work, and the measures

| Measure | Passes when |
|---|---|
| `tools/check_a.py` | it prints no failure |

## 4. Resources

## 5. Storage and control

## 6. Work packages

| Work product | Budget | Estimate | Actual | Pull requests |
|---|---|---|---|---|
| `book/01-a.md` | 5 | | 12 | 1 |
| `tools` | | 20 | | |

## 7. Monitoring
"""

    def tree(self, plan=None, workflow="run: python3 tools/check_a.py\n"):
        self.write("example/plan.md", plan or self.PLAN)
        self.write(".github/workflows/gates.yml", "on:\n  pull_request:\n" + workflow)
        self.write("budgets.toml", '[[budget]]\nglob = "book/[0-9]*.md"\nwords = 5\n')
        self.write("tools/check_a.py", "")
        self.write("book/01-a.md", "one")
        return check_plan.check(self.root)

    def test_a_plan_that_is_what_the_repository_does_passes(self):
        self.assertEqual(self.tree(), ([], 2))

    def test_a_missing_section_fails(self):
        failures, _ = self.tree(self.PLAN.replace("## 4. Resources\n\n", ""))
        self.assertEqual(len(failures), 1)
        self.assertIn("its sections are", failures[0])

    def test_a_planned_measure_the_workflow_does_not_run_fails(self):
        failures, _ = self.tree(workflow="run: true\n")
        self.assertEqual(failures, ["it names tools/check_a.py as a measure, and .github/workflows/gates.yml "
                                    "does not run it"])

    def test_a_measure_the_workflow_runs_and_the_plan_leaves_out_fails(self):
        failures, _ = self.tree(workflow="run: python3 tools/check_a.py && python3 tools/check_b.py\n")
        self.assertEqual(failures, [".github/workflows/gates.yml runs tools/check_b.py, which the plan does not name"])

    def test_a_measure_that_does_not_exist_fails(self):
        failures, _ = self.tree(self.PLAN.replace("check_a.py` |", "check_a.py`, `tools/check_c.py` |"))
        self.assertEqual(failures, ["it names tools/check_c.py, which does not exist"])

    def test_a_work_package_of_a_path_that_is_not_there_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| `tools` |", "| `tooling` |"))
        self.assertEqual(failures, ["a work package names tooling, which is not in the repository"])

    def test_a_budget_that_is_not_the_budget_tables_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| 5 | | 12 |", "| 6 | | 12 |"))
        self.assertEqual(failures, ["`book/01-a.md`: its budget is 5 in budgets.toml, and the plan says 6"])

    def test_a_work_package_with_no_number_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| | 20 | | |", "| | | | |"))
        self.assertEqual(failures, ["`tools`: neither an estimate nor an actual"])

    def test_an_actual_without_its_pull_request_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| 12 | 1 |", "| 12 | |"))
        self.assertEqual(failures, ["`book/01-a.md`: an actual, and no pull request it was read from"])


    def test_a_step_that_cannot_fail_does_not_run_its_check(self):
        named = ["it names tools/check_a.py as a measure, and .github/workflows/gates.yml names it and does not "
                 "run it so that it can fail"]
        for workflow in ("# run: python3 tools/check_a.py\n",
                         "- name: a\n  if: false\n  run: python3 tools/check_a.py\n",
                         "- name: a\n  continue-on-error: true\n  run: python3 tools/check_a.py\n",
                         "run: python3 tools/check_a.py || true\n",
                         "run: echo skipped tools/check_a.py\n",
                         "run: python3 tools/check_a.py | tee log\n"):
            self.assertEqual(self.tree(workflow=workflow)[0], named, workflow)

    def test_a_step_that_always_runs_or_pipes_with_pipefail_counts(self):
        for workflow in ("- name: a\n  if: always()\n  run: python3 tools/check_a.py\n",
                         "- name: a\n  run: |\n    set -o pipefail\n    X=1 python3 tools/check_a.py | tee log\n"):
            self.assertEqual(self.tree(workflow=workflow)[0], [], workflow)

    def test_a_workflow_that_does_not_run_on_a_pull_request_fails(self):
        self.tree()
        self.write(".github/workflows/gates.yml", "on:\n  workflow_dispatch:\nrun: python3 tools/check_a.py\n")
        self.assertEqual(check_plan.check(self.root)[0],
                         [".github/workflows/gates.yml does not run on a pull request, where the plan enters "
                          "every measure"])

    def test_a_command_the_plan_names_as_a_measure_is_one_the_workflow_runs(self):
        plan = self.PLAN.replace("| `tools/check_a.py` |", "| `tools/check_a.py`, the tests (`ctest`) |")
        self.assertEqual(self.tree(plan)[0],
                         ["it names ctest as a measure, and .github/workflows/gates.yml does not run it"])
        self.assertEqual(self.tree(plan, "run: |\n  python3 tools/check_a.py\n  ctest --test-dir build\n")[0], [])

    def test_a_measure_named_only_in_the_plans_prose_is_not_planned(self):
        plan = self.PLAN.replace("| `tools/check_a.py` | it", "| nothing | it").replace(
            "## 1. Objectives\n", "## 1. Objectives\n\nSee `tools/check_a.py`.\n")
        self.assertEqual(self.tree(plan)[0],
                         [".github/workflows/gates.yml runs tools/check_a.py, which the plan does not name"])

    def test_a_work_package_row_of_any_spacing_is_read(self):
        for row in ("|`tooling` | | 20 | | |", " | `tooling` | | 20 | | |", "|\t`tooling` | | 20 | | |"):
            failures, count = self.tree(self.PLAN.replace("| `tools` | | 20 | | |", row))
            self.assertEqual((failures, count),
                             (["a work package names tooling, which is not in the repository"], 2), row)

    def test_a_work_package_that_names_no_path_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| `tools` |", "| The tools |"))
        self.assertEqual(failures, ["a work package names no path: The tools"])

    def test_a_path_outside_the_repository_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| `tools` |", "| `/etc/passwd` |"))
        self.assertEqual(failures, ["a work package names /etc/passwd, which is not in the repository"])

    def test_a_budget_left_out_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| 5 | | 12 |", "| | | 12 |"))
        self.assertEqual(failures, ["`book/01-a.md`: its budget is 5 in budgets.toml, and the plan gives none"])

    def test_a_pull_request_that_is_not_a_number_fails(self):
        failures, _ = self.tree(self.PLAN.replace("| 12 | 1 |", "| 12 | twenty |"))
        self.assertEqual(failures, ["`book/01-a.md`: an actual, and no pull request it was read from"])


class Baseline(Tree):
    def git(self, *arguments):
        ran = subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                              "-c", "commit.gpgsign=false", *arguments], capture_output=True, text=True, check=True)
        return ran.stdout.strip()

    TABLE = ["| Requirement | Kind | Test |", "|---|---|---|", "| MON-001 One | Promise | t |"]

    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        for item in check_baseline.ITEMS:
            self.write(item if "." in item.rsplit("/", 1)[-1] else item + "/a.txt", item)
        # The tools the record's commit carries: the check runs them again on that commit.
        self.write("tools/check_baseline.py", (TOOLS / "check_baseline.py").read_text(encoding="utf-8"))
        self.write("tools/check_trace.py", "print(" + repr("\n".join(self.TABLE)) + ")\n")
        self.write("tools/check_decisions.py", "print('- Accepts: MON-001 00000000')\n")
        self.write(check_baseline.DECISIONS, "## D-001 One\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "one")
        self.commit = self.git("rev-parse", "HEAD")

    def record(self, commit=None, result="passed", drop=None, extra=""):
        commit = commit or self.commit
        lines = [f"- Commit: `{commit}`", "- Date: 2999-12-17", "- Purpose: a test", "- Decisions: D-001",
                 "- Accepts: MON-001 00000000", "", "## Items", ""]
        lines += [f"| `{item}` | `{check_baseline.hash_at(self.root, self.commit, item)}` |"
                  for item in check_baseline.ITEMS if item != drop]
        return "\n".join(lines + [extra, "", "## Results", "", self.TABLE[0] + " Result |", self.TABLE[1] + "---|",
                                  f"{self.TABLE[2]} {result} |", ""])

    def test_a_record_of_its_commit_passes(self):
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record()), [])

    def test_a_record_edited_to_another_hash_fails(self):
        mine = check_baseline.hash_at(self.root, self.commit, "tools")
        text = self.record().replace(mine, "0" * 40)
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text),
                         [f"0.1.md: tools is not 00000000 at commit {self.commit[:8]}"])

    def test_a_record_without_a_configuration_item_fails(self):
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record(drop="tools")),
                         ["0.1.md: the configuration item tools is not in it"])

    def test_a_record_of_something_that_is_not_an_item_fails(self):
        text = self.record(extra=f"| `notes` | `{'1' * 40}` |")
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text),
                         ["0.1.md: notes is not a configuration item"])

    def test_a_record_lists_the_items_of_the_tool_at_its_commit(self):
        last = check_baseline.ITEMS[-1]
        text = re.sub(r"(?ms)^ITEMS = \[.*?\]", "ITEMS = " + json.dumps(check_baseline.ITEMS[:-1]),
                      (TOOLS / "check_baseline.py").read_text(encoding="utf-8"), count=1)
        self.write("tools/check_baseline.py", text)
        self.git("commit", "-q", "-am", "an older tool, with a shorter list")
        self.commit = self.git("rev-parse", "HEAD")
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record(drop=last)), [])
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record()),
                         [f"0.1.md: {last} is not a configuration item"])

    def test_a_result_row_of_another_shape_is_still_read(self):
        text = self.record().replace("| MON-001 One | Promise | t | passed |", "|\tMON-001 One | Promise | t | failed |")
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text),
                         ["0.1.md: a result is 'failed', and a baseline is of what passed",
                          f"0.1.md: its results are not the rows commit {self.commit[:8]} gives"])

    def test_results_that_are_not_the_commits_rows_fail(self):
        for old, new in (("| MON-001 One | Promise | t | passed |\n", "| MON-001 One | Promise | u | passed |\n"),
                         ("| MON-001 One | Promise | t | passed |\n",
                          "| MON-001 One | Promise | t | passed |\n| MON-002 Two | Promise | t | passed |\n")):
            self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record().replace(old, new)),
                             [f"0.1.md: its results are not the rows commit {self.commit[:8]} gives"])

    def test_a_decisions_or_accepts_line_that_is_not_the_commits_fails(self):
        for item, old, new in (("Decisions", "D-001", "D-001, D-099"), ("Accepts", "MON-001 0", "MON-777 0")):
            text = self.record().replace(f"- {item}: {old}", f"- {item}: {new}")
            self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text),
                             [f"0.1.md: its {item} line is not what commit {self.commit[:8]} gives"])

    def test_a_date_that_is_no_date_or_before_the_commit_fails(self):
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record().replace("2999-12-17", "2999-02-31")),
                         ["0.1.md: its date is no date"])
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record().replace("2999-12-17", "1999-01-01")),
                         ["0.1.md: its date is before its commit's"])

    def test_a_head_item_or_a_configuration_item_written_twice_fails(self):
        text = self.record().replace("- Commit:", f"- Commit: `{'0' * 40}`\n- Commit:")
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text), ["0.1.md: 2 '- Commit:' items"])
        mine = f"| `tools` | `{check_baseline.hash_at(self.root, self.commit, 'tools')}` |"
        text = self.record().replace(mine, f"| `tools` | `{'f' * 40}` |\n{mine}")
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text), ["0.1.md: tools is in it 2 times"])

    def test_two_records_of_one_commit_fail(self):
        self.write(check_baseline.BASELINES + "/0.1.md", self.record())
        self.write(check_baseline.BASELINES + "/0.2.md", self.record())
        ran = subprocess.run([sys.executable, str(TOOLS / "check_baseline.py"), "--root", str(self.root)],
                             capture_output=True, text=True, check=False)
        self.assertIn("check_baseline: 0.1.md and 0.2.md name one commit, and a commit has one baseline", ran.stdout)
        self.assertEqual(ran.returncode, 1)

    def test_a_result_that_did_not_pass_fails(self):
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record(result="failed")),
                         ["0.1.md: a result is 'failed', and a baseline is of what passed"])

    def test_a_record_with_no_results_fails(self):
        text = self.record().replace("| MON-001 One | Promise | t | passed |", "")
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text),
                         ["0.1.md: it holds no results", f"0.1.md: its results are not the rows commit {self.commit[:8]} gives"])

    def test_a_commit_that_is_not_in_the_history_fails(self):
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", self.record(commit="2" * 40)),
                         ["0.1.md: commit 22222222 is not in this history"])

    def test_a_missing_head_item_fails(self):
        text = self.record().replace("- Purpose: a test\n", "")
        self.assertEqual(check_baseline.check_record(self.root, "0.1.md", text), ["0.1.md: no '- Purpose:' item"])

    def test_the_status_names_what_changed_since_the_newest_baseline(self):
        records = {"0.1.md": self.record()}
        self.assertEqual(check_baseline.status(self.root, records), "since 0.1.md, 0 commits: no item changed")
        self.write("tools/a.txt", "changed")
        self.git("commit", "-q", "-am", "two")
        self.assertEqual(check_baseline.status(self.root, records), "since 0.1.md, 1 commits: tools changed")
        self.assertEqual(check_baseline.status(self.root, {}), "no baseline yet")

    def test_writing_refuses_a_tree_with_uncommitted_changes(self):
        self.write("tools/a.txt", "changed")
        self.assertEqual(check_baseline.write(self.root, "0.1", self.root / "none.xml", "a test"),
                         ["the tree has uncommitted changes, so no commit is what would be recorded"])


if __name__ == "__main__":
    unittest.main()


