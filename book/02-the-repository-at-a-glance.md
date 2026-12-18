<!-- Copyright 2026 Timothy Place -->

# The repository at a glance

This chapter shows the whole repository once, before the chapters that take one work product
each. Look at two things: the table of what you are asked to read, and the table of what CI
compares. Leave how each tool works to its own chapter.

## What is in the tree

Look at the three folders. Everything the book describes is in one of them, as text.

```text
book/        the chapters, in MyST, and myst.yml, their table of contents
tools/       eight checks, each one Python file, and their own tests
example/
  requirements/monitor.sdoc     what the monitor must do
  model/monitor.sysml           its parts, and which requirement each part answers
  design/level.md, threads.md   how each part works, with a model that runs in the page
  include/monitor/              the code: six headers
  tests/                        the tests, each marked with what it verifies
budgets.toml                    the limit in words of every work product
.github/workflows/gates.yml     what CI runs on every pull request
```

Nothing is kept anywhere else. There is no wiki, no modelling tool with a database of its own,
and no spreadsheet. That is rule 2 of chapter 1 as a layout: a check can only compare what it
can read, and it reads files in git.

Each work product is in a plain text format with an open tool behind it. The requirements are in
StrictDoc's format, the model in textual SysML v2, the designs and the book in Markdown. You do
not need to know any of them yet. Chapters 3 to 5 introduce one each, and an appendix lists the
pinned versions.

## The example

Look at the picture in words below; it is all you need of the example for now.

The example is a signal level monitor, the kind of meter a mixing desk shows beside a fader. It
has four parts and a fifth that joins them.

- An interrupt hands over a block of 48 samples a thousand times a second. A **queue** takes
  the block without waiting.
- A measuring thread pops the blocks. A **high-pass filter** removes any constant offset, and
  a **meter** follows the level with a fast attack and a slow return, as the broadcast standard
  EBU Tech 3205-E describes.
- A hundred times a second the meter produces a reading in hundredths of a decibel. A
  **mailbox** carries the newest reading to whichever thread displays it.
- The **monitor** holds the four and offers three calls, one for each thread.

% holds 354: wc -l example/include/monitor/*.h :: (\d+) total
% holds 729: wc -l example/tests/*.cpp :: (\d+) total
It is deliberately small. The six headers are 354 lines and the six test sources 729
(`wc -l example/include/monitor/*.h example/tests/*.cpp`). It is still large enough to need
everything the method has. Its requirements quote numbers. Its parts have interfaces. One of
its designs is about arithmetic, where the risk is a wrong number, and the other is about
threads, where the risk is a rare interleaving that no test happens to reach.

## What you are asked to read

Look at the right-hand column. It is the whole of what the method asks the person who decides
to read about this example.

% holds 1,495: python3 tools/check_budgets.py :: monitor\.sdoc: (\d+) of
% holds 805: python3 tools/check_budgets.py :: monitor\.sysml: (\d+) of
% holds 1,375: python3 tools/check_budgets.py :: level\.md: (\d+) of
% holds 1,346: python3 tools/check_budgets.py :: threads\.md: (\d+) of

| Work product | Its question for you | Budget in words | Words now |
|---|---|---|---|
| Requirements, `monitor.sdoc` | Is this what the software must do? | 1,500 | 1,495 |
| Architecture model, `monitor.sysml` | Are these the right parts, and may they depend on each other so? | 900 | 805 |
| Design of the arithmetic, `level.md` | Is this the right way to compute it, and are its limits acceptable? | 2,000 | 1,375 |
| Design of the threads, `threads.md` | The same, for what passes between threads | 2,000 | 1,346 |

:::{figure} figures/budgets.svg
:alt: Four bars, each a work product's words against its budget.

The same four, drawn. Every figure in this book is drawn by `tools/check_drawings.py`, and CI fails when one is not what would be drawn today. Eleven are drawn from the work product they show; the two about catenae in chapters 1 and 10 take its figures from `book/sources/catenae.toml`, which a person copied.
:::

% holds 5,021: python3 tools/check_budgets.py :: example/(?:requirements/monitor\.sdoc|model/monitor\.sysml|design/\w+\.md): (\d+) of
`python3 tools/check_budgets.py` prints the third and fourth columns and fails when a file
passes its budget or has none. The four files come to 5,021 words, about two chapters of this book, for a
component with fourteen requirements, five parts and six units of design. You read each when it
is written, so the reading is spread over four sittings, and each sitting ends in a decision.

The code and the tests are not in the table. You may read them, and 354 lines is not much, but
the method does not rest on your doing so. It rests on the checks in the next section, which
hold the code to the pages you did read.

% holds 1,495: python3 tools/check_budgets.py :: monitor\.sdoc: (\d+) of
The requirements stand at 1,495 words of 1,500. The next requirement will not fit. That is the
budget working: before a fifteenth is added, either one is cut or you decide, knowingly, that
this component deserves a longer sitting.

## The chain

Look at one row of the table below and follow it from left to right. Every requirement has
such a row, and a check fails when a link in one is missing.

A requirement is answered by a part of the model. A part's working is described by one or more
units in a design. A unit is exercised by a test, and the test names both the unit and the
requirement in a comment above it. `python3 tools/check_trace.py --table` prints the chain.
These are three of its fourteen rows:

| Requirement | Kind | Part | Unit | Test |
|---|---|---|---|---|
| MON-002 Bursts | Promise | Meter | MON-U02 | `level_numbers.cpp`: `bursts()` |
| MON-009 The interrupt | Promise | BlockQueue | MON-U04 | `monitor_calls.cpp`: `a_refused_push_does_not_wait()`; `threads_stress.cpp`: `the_queue()` |
| MON-011 Blocks lost | Limit | BlockQueue, LevelMonitor | MON-U04, MON-U06 | `threads_numbers.cpp`: `dropped_over()`, and four more |

:::{figure} figures/chain.svg
:alt: MON-011 followed from its stakeholder need through its two parts and two units to its five tests.

MON-011's row, drawn whole. Each column is written once, in the file named under its heading.
:::

A *Promise* says what the software does. A *Limit* says where a promise stops: MON-011 states
how many blocks are lost when the measuring thread is held up. Chapter 3 explains why a limit
is a requirement of its own.

Automotive SPICE calls this chain *traceability*, and asks for it in both directions between
requirements, architecture, design, units and verification measures. Many projects keep it as a
table that somebody maintains. Here nobody maintains it. Each link is written once, in the work
product that owns it, and the table is printed from them.

## The gates

Look at the middle column: it names the two neighbours each gate compares. This is the
attention you are not spending.

CI runs one job on every pull request, and a change reaches `main` only by a pull request the
maintainer merges. The job's steps are the gates.

| Gate | What it holds against what | Command |
|---|---|---|
| Budgets | Each work product against its limit in words | `tools/check_budgets.py` |
| Banners | Each file against the copyright line, and that no licence is named | `tools/check_banners.py` |
| Requirements | The requirements against their grammar | `strictdoc export` |
| Model | The model against the tree of files and the `#include` lines, and against the list of requirements | `tools/check_model.py` |
| Design | Each design's units against the model's parts, and each number in the page against the cell that prints it | `tools/check_design.py` |
| Trace | Each requirement and each unit against the tests that are built and called | `tools/check_trace.py` |
| Decisions | Each requirement marked Accepted against the decision that accepted its text | `tools/check_decisions.py` |
| Plan | The plan's measures against the workflow's steps, and its work packages against the tree and the budgets | `tools/check_plan.py` |
| Baselines | Each baseline against the commit it names | `tools/check_baseline.py` |
| Code | The code's printed numbers against the design's, line for line, and the tests' verdicts | `cmake`, `ctest` |
| Threads | The same tests, with real threads, under the thread sanitizer | `ctest`, a second build |
| No heap | The compiled monitor against the list of symbols an allocator, an exception or run-time type information would need | `tools/check_no_heap.py`, from `ctest` |
| Book | Each chapter against the table of contents and the files it links to | `tools/check_book.py` |
| Figures | Each figure this book marks against what its command prints today | `tools/check_figures.py` |
| Drawings | Each drawing in this book against the work product it is drawn from | `tools/check_drawings.py` |

:::{figure} figures/gates.svg
:alt: A grid of six checks against ten work products, with a dot where a check reads one.

The neighbours, drawn from the paths at each tool's head. A line joins the work products one check holds against each other. The checks that hold one product against a limit of its own, such as the budgets, are not in it.
:::

The job takes about a minute. The run on the commit that added the allocator scan started at
14:27:53 and ended at 14:28:55
(`gh api repos/tap/processtap/actions/runs/50074222654/jobs`).

% holds 2,605: wc -l tools/check_*.py :: (\d+) total
The tools are small enough to read. The twelve checks are 2,605 lines of Python between them
(`wc -l tools/check_*.py`), each one file with no dependency, so you can copy one into your
own repository as it stands.

### What a gate catching something looks like

Look at this once, so that a red check later means something to you.

The meter's slow level rises by a constant, 225. The design chose it by fitting the standard's
table of bursts, and the design's page prints the level each burst reaches. Suppose an agent,
tidying, changes the constant to 226 in `example/include/monitor/meter.h`. Build and run the
tests:

```text
1/8 Test #1: level_numbers ........................   Passed
2/8 Test #2: level_numbers_are_the_designs ........***Failed
level.md: level_numbers printed a line that is not the design's:
  5000 Hz, 1.5 ms        -940  allowed  -1000 to   -800  holds
```

The first test passed. Every burst is still inside the tolerance the requirement allows, so a
test that asserts only the requirement's bounds lets the change through. That is the failure
chapter 1 reported from catenae, where a changed rounding passed 178 tests. The second test
compares what the code prints with what the design's page prints, and eighteen lines differ; the
one shown reads -940 where the design says -941.

The gate has not decided anything. It may be that 226 is better. What it has done is refuse to
let the code and the design disagree silently, and so it has turned a change you would never
have seen into a question on one page: the design is changed first, its cells are run again,
and you read the new numbers.

### The checks are checked

Look at the count, and leave the tests themselves.

% holds 142: python3 -m unittest discover -s tools/tests :: Ran (\d+) tests
A check that never fails is worth nothing, and catenae's model check reported 0 failures over
a stale model. So each tool here has tests that seed the defect it exists to find and require
the tool to fail: a file over budget, a part that owns a file that is not there, a design
whose printed number is not its cell's, a requirement with no test. There are 142 of them
(`python3 -m unittest discover -s tools/tests`), and they are the first gate to run.

## What no gate holds

Look at this list as closely as the tables above. It is where your attention is still needed,
and where an assessor will ask a person and not a script.

- **Whether a requirement is the right one.** A gate holds that MON-002 is well formed, is
  answered by a part and has a test. Only you can say that a meter should follow the standard's
  bursts at all.
- **Whether a design's choice is a good one.** The gate holds that the page's numbers are what
  its model prints and what the code prints. It does not hold that a two-level detector was a
  better choice than a longer table.
- **Whether a test is strong.** The trace holds that a test names a requirement and is run. A
  test that names MON-009 and asserts nothing would pass it. The printed lines narrow this gap
  for anything with a number; for the rest, chapter 6 says what a review looks for.
- **The linked image on a target.** The allocator scan reads the monitor compiled alone on the
  build machine. A project with a real target runs the same scan over its linked image.
- **A figure with no mark.** This book's figures are held where a comment above the passage
  names the command that prints them. A time, a figure from catenae and the output of a seeded
  change have no such command and are checked by hand.
- **Acceptance.** A gate holds that a requirement marked Accepted is the text a decision
  accepted. It cannot accept one; chapter 7 covers how a decision is made and recorded.

Chapter 1's second rule ended with a warning: a check that reports 0 failures tells you only
about what it reads. This section is the other half of each gate's description, and each of the
following chapters ends with one like it.

## To run it yourself

Leave this section until you want to try the example.

```sh
python3 -m unittest discover -s tools/tests
python3 tools/check_budgets.py
python3 tools/check_design.py
python3 tools/check_trace.py --table
cmake -S example -B build && cmake --build build && ctest --test-dir build
```

These need Python 3.11, CMake and a C++17 compiler, and nothing else. The requirements gate,
the model gate and the book's build each need one pinned tool; the appendix on tools says how
to fetch them, and `.github/workflows/gates.yml` is the exact record of what CI does.

The next four chapters take the work products in the order they are written: requirements, the
model, the design, and verification.
