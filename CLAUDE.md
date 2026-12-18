<!-- Copyright 2026 Timothy Place -->

# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this is

**ProcessTap**: a short book (`book/`), tools (`tools/`) and a worked example (`example/`) on
writing requirements, architecture and detailed design that serve the person who decides and
meet Automotive SPICE 4.0 at capability level 2. `docs/statement.md` is the plan on one page and
the one home of what is settled. Read it first.

The thesis leads everything, and every chapter and tool is judged by it: when agents write most
of the text, the scarce resource is the attention of the person who decides, so every work
product is sized and shaped for a human to review, and CI holds it against its neighbours.

## How to work here

- **The maintainer decides.** Ask before any decision `docs/statement.md` does not already make.
  Bring a choice as a short question with a recommendation, never as a document to read.
- **Short, by budget.** A chapter is at most 2,500 words, an appendix 1,500. A page written for a decision is one
  page. If a work product grows past what one person reviews in one sitting, cut it; do not ask
  for more attention.
- **A measured number is quoted with the command that reproduces it.** A number that cannot be
  reproduced is not written down. Claims about ASPICE are checked against the standard's text,
  not written from memory.
- **The book follows its own method.** It is built by the tools it describes, and what it tells
  the reader to check, this repository checks.
- **Code may be cribbed from catenae** (`tap/catenae`), the maintainer's library and the book's
  case study. The example itself is new.
- **No license is chosen yet.** Add no license file and no SPDX or other license identifier.
  The banner is `Copyright 2026 Timothy Place`: `<!-- ... -->` in Markdown, `//` in C and C++,
  `#` in Python and CMake.
- The book, the tools and the example serve C and C++ projects only. The tools themselves are
  Python, each one file with no dependency, so a reader can copy one as it stands. The example is C++17.

## Checks

```sh
python3 -m unittest discover -s tools/tests    # the checks' own battery
python3 tools/check_budgets.py                 # budgets.toml: every Markdown file has a budget
python3 tools/check_banners.py                 # the banner, and no licence
(cd book && npm ci) && python3 tools/check_book.py   # the book builds, whole, links resolved
strictdoc export --formats html --output-dir /tmp/requirements example/requirements
                                               # the requirements parse (tools/strictdoc/requirements.txt)
tools/fetch_opensysml.sh DIR                   # the pinned validator; prints PROCESSTAP_OPENSYSML=...
python3 tools/check_model.py                   # the model is valid and agrees with the tree
python3 tools/check_design.py                  # a design's units against the model, its numbers against its cells
python3 tools/check_trace.py                   # every requirement and unit has a test that is built and run
python3 tools/check_decisions.py               # each decision whole; what was accepted is what is there
python3 tools/check_figures.py                 # a figure the book marks is what its command prints today
python3 tools/check_drawings.py                # each drawing is what its work product draws today (--write draws)
python3 tools/check_plan.py                    # the plan's measures are the workflow's, its packages the tree's
python3 tools/check_baseline.py                # each baseline is the commit it names (needs the whole history)
cmake -S example -B build && cmake --build build && ctest --test-dir build
                                               # the example, its tests, and the code against the design
python3 tools/tests/quick_start.py             # appendix C on starter/, in a repository of its own
```

CI runs all fifteen on every pull request (`.github/workflows/gates.yml`). A new Markdown file
needs a row in `budgets.toml`, and a new chapter a line in `book/myst.yml`. No figure is drawn
by hand: a new one is a function in `tools/check_drawings.py`.

## Git

- The first commit went to `main`. Everything after goes on a `claude/` branch and reaches
  `main` by a pull request the maintainer merges.
- A commit message is a one-line subject that says what changed, then a body in plain sentences.
- A pull request's description opens with a section headed "What to read": the files that need
  the maintainer, in order, each with its length in words.
- Never open a pull request unless asked.
