<!-- Copyright 2026 Timothy Place -->

# Tools

Each tool is one Python file with no dependency beyond Python 3.11, so it can be copied into
another repository as it stands. Each says in its opening comment what it holds and why.

| Tool | What it holds | Configured by |
|---|---|---|
| `check_budgets.py` | A work product's length in words, and that every covered file has a budget | `budgets.toml` at the root |
| `check_book.py` | Every chapter is in the table of contents, its links to files resolve, and MyST builds and exports each with no warning | `book/myst.yml` |
| `check_figures.py` | A figure a page quotes, marked `% holds FIGURE: COMMAND :: EXPRESSION` above its passage, is what the command prints today and is written under its mark | `BOOK`, `REACH` in the tool |
| `check_drawings.py` | Thirteen drawings: eleven computed from the work product each shows (the trace, the model, the needs, the budgets, the decisions, the plan, a review and its briefs, the paths at each tool's head) and two from figures a person copied into `book/sources/catenae.toml`, each of which the page it names must also write. It fails when a committed drawing is not today's, is not well-formed XML, is not one of the thirteen, or is shown by no page; `--write` draws them. It imports `check_trace.py` and runs `check_budgets.py`. Its drawings are this book's: in a repository of your own, change its paths or leave it out | `FIGURES`, `PAGES`, `CHAIN_OF`, `READ`, `OUTSIDE` in the tool |
| `check_model.py` | The architecture model is valid, every file has one owning part, includes follow the model's dependencies and every dependency is used, every requirement is satisfied by a part | `example/model/`, OpenSysML from `fetch_opensysml.sh` |
| `check_design.py` | A design has the fixed sections, its units name parts and files of the model and answer exactly the requirements the model gives their part, every cell belongs to a unit, and every number in the page is what its cells print | `example/design/`, `example/model/monitor.sysml` |
| `check_trace.py` | Every requirement, Promise or Limit, and every unit of design is named by a test that the build names and that is called outside a comment, in a file with no conditional directive; `--table` prints requirement, part, unit and test, and `--results` adds a run's result to each and fails on one that did not pass | `example/requirements/`, `example/design/`, `example/tests/` |
| `check_decisions.py` | Each decision has the fixed items in order, and a requirement marked Accepted is accepted by a decision whose fingerprint is that of its text now; `--release` refuses any that is still Proposed; `--accept` prints the line that accepts | `example/decisions.md`, `example/requirements/` |
| `check_plan.py` | The plan has its fixed sections, every check it names as a measure exists and is run by the workflow and the workflow runs none it leaves out, and each work package names paths that exist, the budget `budgets.toml` gives, and an estimate or an actual | `example/plan.md`, `budgets.toml`, `.github/workflows/gates.yml` |
| `check_baseline.py` | Each baseline names a commit in the history, the git hash of every configuration item at that commit, and results that all passed, and its items, decisions, fingerprints and rows are what that commit's own tools write for it; prints which items changed since the newest; `--write` records the commit checked out, and refuses a dirty tree, a Proposed requirement and a row that did not pass | `example/baselines/`, the list `ITEMS` in the tool |
| `check_no_heap.py` | The compiled code needs no allocator, exception or run-time type information from outside itself, read from its undefined symbols | the objects it is given; `--nm` |
| `check_banners.py` | The copyright banner in each source and page, and that no licence is named | `HOLDERS`, `NO_LICENCE` in the tool |

A tool reads this repository's layout, with the work products under `example/`. What is yours
to change is one block at each tool's head, under the comment "Yours to change": paths, the
model's top part, the generated package's name, the banner's holders. The tools' tests pin
their own paths and pass whatever you change. `tests/quick_start.py` copies `starter/` and the
tools into an empty repository, makes those edits (its `CHANGES` table is all of them), runs
every step's check, and seeds three defects that must fail.

`check_model.py --write-requirements` writes the package of requirements the model imports.

`review_briefs.md` is not a check: it is what a reviewing agent and a verifying agent are told,
with the four questions asked of the example.

```sh
python3 tools/check_budgets.py
python3 tools/check_banners.py
python3 tools/check_design.py            # --write runs the cells and writes their outputs
python3 tools/check_trace.py             # --table prints the whole chain; --tables adds the needs and the parts
python3 tools/check_trace.py --table --results FILE   # FILE from ctest --output-junit
python3 tools/check_decisions.py         # --release before a release; --accept ID ... prints an Accepts line
python3 tools/check_plan.py
python3 tools/check_baseline.py          # --write NAME --results FILE records the commit checked out
python3 tools/check_design.py --printed-by PROGRAM DESIGN   # a test's output is the design's, line for line
(cd book && npm ci) && python3 tools/check_book.py
python3 -m unittest discover -s tools/tests    # each check shown to fail on its defect
```

The book's build tool is pinned: `npm ci` installs the MyST version `book/package-lock.json`
names. MyST's `--strict` does not fail an export on an unknown role or a reference with no
target, so `check_book.py` reads the build's output for them.
