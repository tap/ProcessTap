<!-- Copyright 2026 Timothy Place -->

# The monitor's plan

One page for all six software processes: `tools/check_plan.py` holds its tables to the
repository, and the maintainer changes it by a pull request like any other work product.

## 1. Objectives

- The monitor meets its accepted requirements, each with a part, a unit and a test that passed.
- Every gate is green on the main branch at every commit.
- Each work product stays inside its budget of words, and costs the maintainer at most 30
  minutes to decide. One that costs more is cut smaller, not given more time.

## 2. Who does what

| Party | Does | Does not |
|---|---|---|
| The maintainer | Decides: accepts requirements, chooses between options, merges | Read what a check can hold |
| The writing agent | Writes every work product, each on a branch, and proposes | Merge, or change an accepted requirement without a decision entry |
| Reviewing agents | Read with one question each; others try to refute them | Edit the repository |

A choice comes to the maintainer as a short question with options and a recommendation. A
work product comes as a pull request whose description says what to read. Nothing else is a
channel: what is not in the repository or a pull request was not communicated.

## 3. The order of work, and the measures

Requirements, then the model, then each design, then code and tests, then a review, then a
baseline. Each step is one or more pull requests. Every verification measure runs on every
pull request and on the main branch; there is no smaller selection, and none for regression.

| Measure | Entered | Passed when |
|---|---|---|
| `tools/check_budgets.py`, `tools/check_banners.py`, `tools/check_book.py`, `tools/check_figures.py`, `tools/check_drawings.py` | every pull request | exit status 0 |
| `tools/check_model.py`, `tools/check_design.py` | every pull request | exit status 0 |
| `tools/check_trace.py`, `tools/check_decisions.py`, `tools/check_plan.py` | every pull request | exit status 0 |
| The example's tests (`ctest`), plain and under the thread sanitizer | every pull request | every test passes; each row of the trace reads `passed` |
| `tools/check_baseline.py` | every pull request | every record is the commit it names |
| A review by agents, with verifiers | before each baseline, and after a change to an accepted requirement | each surviving finding is closed or decided |

A baseline is written when a review's findings are closed, by `check_baseline.py --write`.

## 4. Resources

The tools are Python's standard library, CMake and a C++17 compiler, StrictDoc and the SysML
validator pinned under `tools/`, and MyST pinned under `book/`. CI is one hosted runner. The
skill the method needs of the maintainer is to read a requirement, a design's numbers and a
page of choices.

## 5. Storage and control

Every work product is a file in git, identified by its path, changed only by a pull request
the maintainer merges, and held to a budget in `budgets.toml`. A requirement is Proposed or
Accepted; a finding is open until the table at the end of its review says what closed it.

## 6. Work packages

Budgets are words. Minutes are the maintainer's. An actual is the time from a pull request's
opening to its merge, summed. It is what the log holds, not what was spent: it counts the
waiting, and it misses a question answered before the pull request opened.

```sh
gh api 'repos/tap/processtap/pulls?state=closed&per_page=100' \
  --jq '.[] | select(.merged_at) | "\(.number) \(.created_at) \(.merged_at)"'
```

| Work product | Budget | Estimate | Actual | Pull requests |
|---|---|---|---|---|
| `example/requirements/monitor.sdoc` | 1500 | | 79 | 4, 9, 21, 26 |
| `example/model/monitor.sysml` | 900 | | 71 | 6, 25 |
| `example/design/level.md` | 2000 | | 55 | 7 |
| `example/design/threads.md` | 2000 | | 12 | 8 |
| `example/include`, `example/tests` | | | 94 | 10, 11, 24 |
| `example/decisions.md` | 1500 | | 10 | 20 |
| `example/reviews/2026-12-17.md` | 800 | | 14 | 22 |
| `tools` | | | 55 | 12, 13, 18, 23 |
| `book`, chapters 1 to 7 | | | 249 | 2, 14, 15, 16, 17, 19, 27 |
| `docs`, `.github/workflows` | | | 301 | 1, 3, 5 |
| `example/plan.md` | 900 | 20 | | |
| `book`, chapters 8 to 10 | | 45 | | |
| `book`, the appendices | | 30 | | |

The first ten rows had no estimate: the plan was written after them. They sum to 940 minutes
over 27 pull requests. Eight of the 27 were open longer than the objective of 30 minutes, all
among the first ten.

## 7. Monitoring

At each baseline the table gains its actuals and the next rows. A package over its estimate by
half, or a work product over its budget, is a deviation: the maintainer is asked whether to
cut it or to change the plan, and the answer is a decision entry.
