<!-- Copyright 2026 Timothy Place -->

# Plans and baselines

The chapters so far showed work products and the checks between them. That is what Automotive
SPICE calls capability level 1: the work gets done and the evidence exists. Level 2 asks one
more thing of each process, that it be *managed*: somebody said beforehand what would be done,
by whom and to what standard, watched whether it was, and can say exactly which versions of
the work products belong together. Most projects answer with a plan nobody reads after week
two and a tag. Look at one page of plan and at one record of a baseline. Leave to CI that the
plan is what the repository does, and that the record is the commit it names.

## What level 2 asks, in two lists

Look at how short the standard's own lists are before deciding how much to write.

Level 2 has two attributes. *Performance management* asks for objectives and a strategy, a
plan with work packages and estimates, the resources and who is responsible, monitoring
against the plan, and managed interfaces between the parties. *Work product management* asks
that you define what each work product must contain and how it is reviewed, define how it is
stored and controlled, do both, and baseline.

Level 2 is rated process by process, which tempts a project into one plan per process. The
standard does not ask for that. Its note to the first practice says a strategy "may not
necessarily be documented specifically for each process", and that elements that apply to
several may be documented jointly. The example has six software processes and one decider, so
it has one page, `example/plan.md`, with a budget of 900 words.

## The plan is a page with a neighbour

Look at the plan's two tables. The prose around them is seven short sections, and the check
fixes their names and order.

The first table lists the verification measures, each with when it is entered and when it
has passed. Chapter 6 owed this:

```text
| Measure | Entered | Passed when |
| `tools/check_trace.py`, `tools/check_decisions.py`, `tools/check_plan.py` | every pull request | exit status 0 |
| The example's tests (`ctest`), plain and under the thread sanitizer | every pull request | every test passes; each row of the trace reads `passed` |
| A review by agents, with verifiers | before each baseline, and after a change to an accepted requirement | each surviving finding is closed or decided |
```

A table like this drifts, because nothing runs a plan. So the plan has a neighbour, the
workflow file. `tools/check_plan.py` fails when the plan names a check the workflow does not
run, and when the workflow runs one the plan leaves out. With the design check's step deleted
from the workflow:

```text
check_plan: example/plan.md: it names tools/check_design.py as a measure, and .github/workflows/gates.yml does not run it
```

A step that cannot fail does not count as run. Comment the step out, give it `if: false` or
`continue-on-error`, or end its command in `|| true`, and the message says the workflow
"names it and does not run it so that it can fail". The first version of this check counted
the tool's name anywhere in the file, and a review found it.

The second table is the work packages, one per work product. Each has its budget in words,
an estimate and an actual in the maintainer's minutes, and the pull requests it took:

```text
| Work product | Budget | Estimate | Actual | Pull requests |
| `example/requirements/monitor.sdoc` | 1500 | | 79 | 4, 9, 21, 26 |
| `example/design/threads.md` | 2000 | | 12 | 8 |
| `example/plan.md` | 900 | 20 | | |
```

:::{figure} figures/packages.svg
:alt: Thirteen work packages as bars of minutes, ten with actuals and three with estimates.

The plan's work packages. The two longest bars are this book and the repository's first pages, not the example.
:::

The units are the thesis. A conventional plan estimates the writer's hours, and here the
writer is an agent whose hours cost little. The scarce quantities are how much you must read
and how long a decision takes you, so those are what the plan budgets. Its objective is that a
work product costs you at most 30 minutes to decide, and that one which costs more is cut
smaller.

The budget column has a neighbour too. Raise the requirements' budget in `budgets.toml` and
leave the plan alone:

```text
check_plan: example/plan.md: `example/requirements/monitor.sdoc`: its budget is 1600 in budgets.toml, and the plan says 1500
```

A budget is how the plan protects your attention, so raising one is a change to the plan, and
it now reaches you as one.

The minutes come from the hosting service, by the command the plan quotes: the time from each
pull request's opening to its merge. The first ten rows sum to 940 minutes over 27 pull
requests, and 8 of the 27 were open longer than 30 minutes. Those rows have no estimate,
because the plan was written after them. That is the wrong order, and the book says so here
because it is what happened: the example reached its first review with no plan at all.

## A baseline is a record a check can hold

Look at one record, `example/baselines/0.1.md`. It has a head, two tables and 283 words.

A tag names a commit. It does not say which files the commit was a baseline *of*, which
decisions were in force, or that anything had passed. An assessor asks all three, and so will
you a year later. The record holds them:

```text
- Decisions: D-001, D-002, D-003, D-004, D-005
- Accepts: MON-001 4ee17578, MON-002 f9386ecf, ...

| `example/requirements` | `43bebde42280093aa9fd71d8db226f2010e607e1` |
| `example/model` | `888109312c25688fab91bd655733a09bbbf822a7` |

| MON-009 The interrupt | Promise | BlockQueue | MON-U04 | monitor_calls.cpp: a_refused_push_does_not_wait(); threads_stress.cpp: the_queue() | passed |
```

The first table gives each *configuration item* its git hash at the commit. There are twelve
items: the requirements, the model, the designs, the code, the tests, the build file, the
decisions, the plan, the reviews, the tools, the budgets and the workflow. The second table is
chapter 6's trace with the results of one run.

Nobody writes this file. `tools/check_baseline.py --write 0.1 --results FILE` writes it for
the commit that is checked out, and refuses when the tree has uncommitted changes, when a
requirement is still Proposed, and when a row did not pass. The record is committed after the
commit it names, since a file cannot contain the hash of a commit that contains it.

Then the check holds it on every pull request. It unpacks the commit the record names, runs
that commit's own tools on it, and compares: the items listed, the decisions, the
fingerprints and every row of the trace must be what the commit gives. Change one digit of a
hash, as someone might to make an old record cover a newer requirement:

```text
check_baseline: 0.1.md: example/requirements is not 53bebde4 at commit 73f187c8
```

Each run also prints the *configuration status*, which is what changed since the newest
baseline. On the commit that added the record:

```text
check_baseline: since 0.1.md, 1 commits: budgets.toml changed
```

That line is never a failure. Work after a baseline is what a baseline is for, and the line
tells you in a glance how far the tree has moved from the last state you signed for.

## What no check holds

- **The minutes.** No check reads them: it would need the network. And they are the log's
  figure, not your attention. They count the time a pull request waited, and they miss every
  question you answered before one was opened.
- **Where the results came from.** The check can hold every row of the record except the
  word `passed`: the run is over. It came from a run on the writer's machine, handed to the
  tool as a file. A project that means its baselines should write them
  in CI, from the report of the run CI itself made.
- **How the commit reaches the main branch.** The record names a commit on a branch. Merge
  the pull request with a merge commit and it stays in the history. Squash or rebase it, and
  the commit is gone and the check fails on the main branch, correctly.
- **That the review came first.** The plan says a baseline follows a review whose findings
  are closed. The tool does not look for one.
- **That the plan is followed where it has no neighbour.** Who decides, the order of work
  and the 30 minutes are sentences. Nothing fails when an actual is three times its estimate;
  the plan says you are asked at the next baseline.
- **Backups.** The repository is on a hosting service and in every clone. Nobody has tried a
  restore.

## What an assessor looks for

| Practice of Automotive SPICE 4.0 | What it asks | In the example |
|---|---|---|
| GP 2.1.1 | Objectives, and a strategy | The plan's sections 1 and 3 |
| GP 2.1.2 | Work packages, with estimates | Section 6 |
| GP 2.1.3, 2.1.4 | Resource needs, responsibilities, and that they are available | Sections 2 and 4 |
| GP 2.1.5 | Monitor against the plan, and adjust | Section 7; the actuals |
| GP 2.1.6 | The parties, and how they communicate | Section 2 |
| GP 2.2.1 | What a work product must contain; review and approval criteria | `budgets.toml`, the sections each check fixes, the measures table |
| GP 2.2.2, 2.2.3 | Storage, control, change control, versions and baselines | Section 5; git; the baseline's record |
| GP 2.2.4 | Review against the criteria, and resolve | Chapter 7 |
| SUP.8 Configuration Management | Items, their properties, control, baselines, status, consistency, backup | The tool's list of items; pull requests; the record and its check; the status line |

Five remarks keep this honest.

GP 2.1.2's note says "schedule and milestones are defined". The plan has an order
and no dates. With one decider and agents that write in minutes, a date would be invented. A
project with a customer has delivery dates, and they go in the plan.

GP 2.1.5 wants evidence that a deviation was seen and acted on. There is none yet. The plan
is one baseline old, and no package has been measured against an estimate.

GP 2.1.4 asks that the individuals doing the work be qualified. The plan names the skill it
needs of the maintainer. It cannot say an agent is qualified, and an assessor will ask what
stands in for that. The answer this book has is the checks and the verifiers, and chapter 9
argues it.

SUP.8 asks for baselines "for internal purposes, and for external product delivery". This one
is internal. Nothing here is delivered, and a delivery would add what is built from the
commit and for whom.

And MAN.3, project management, is a process of its own that this page does not claim. It has
no scope statement, no feasibility and no risks. It plans six processes of one small example.

The next chapter is about working with agents.
