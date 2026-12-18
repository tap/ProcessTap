<!-- Copyright 2026 Timothy Place -->

# Appendix C: a quick start

This is the order in which to bring the method into a repository of your own. Each step ends
with a check that is green, and each is one pull request, so you can stop after any of them
and keep what you have. If the code exists already, read chapter 10 first: its order differs.

## Before anything: what you copy, and what you change

Copy `starter/` and `tools/` into an empty repository. The starter is the smallest tree the
checks pass on: a stakeholder need, two requirements with their grammar, a model of two parts, one design with one
unit, a header, a test, a build file that holds the code to the design, one decision, a
budget table and a workflow. Each step below replaces a piece of it with yours.

The checks are one file each with no dependency. This repository keeps its work products
under `example/`, and yours will not, so each tool has one block at its head that is yours to
change:

```sh
grep -n -A12 '^# Yours to change' tools/check_*.py
```

It holds paths, the name of the model's top part, the name of the package of requirements the
model imports, and in `tools/check_banners.py` the holders a banner may name. Add your name
there and leave the one that is there: the tools you copied keep their author's line.
`CHANGES` in `tools/tests/quick_start.py` is every edit the starter's layout needs, and CI
here runs that script on every pull request, so the edits are known to work:

```sh
python3 tools/tests/quick_start.py --keep ../mine    # the starter and the tools, edited, in ../mine
```

The tools' own tests pin their paths, so they pass whatever you changed:

```sh
python3 -m unittest discover -s tools/tests
```

Three things the checks assume. They read only files git tracks, so `git add` a file before
you expect a check to see it. `check_banners.py` refuses a licence file until you set
`NO_LICENCE = False`. And this repository has chosen no licence yet, as its
README says.

## The steps

**1. The brief, the budgets and the branch.** Write your `CLAUDE.md`: who decides, the
budgets, that numbers come with commands, that everything arrives by pull request, and that
each pull request's description opens with what to read. Give it a budget. Give every
Markdown file a row in `budgets.toml`. Protect the main branch so that only you merge. Green
when `tools/check_budgets.py` and `tools/check_banners.py` pass. Chapters 2 and 9.

**2. Requirements for one component.** Choose a component small enough to finish. Write what
its stakeholder needs of it, a few sentences without numbers, and then its
requirements as WHEN and THEN with a rationale, each a Promise or a Limit, all Proposed. Do
not accept them yet. Green when StrictDoc exports them, by the command in the starter's
workflow. Chapter 3.

**3. The model, with planned parts.** Name the parts, the files each will own, what may
depend on what, and which requirement each satisfies. Mark the parts planned if there is no
code. Write the generated package with `tools/check_model.py --write-requirements`. Green
when `tools/check_model.py` passes. Chapter 4.

**4. One design, before its code.** Units first, each with a small model in the page that
prints its numbers. Expect the model to contradict a requirement or two. That is the step
working: restate the requirement now, while it costs a sentence. Green when
`tools/check_design.py` passes. Chapter 5.

**5. Accept the requirements.** Now that a design has tested them, accept them in one
decision entry with their fingerprints. Green when `tools/check_decisions.py` passes.
Chapter 7.

**6. Code and tests.** Each test names the requirement or unit it holds, and prints the
design's lines; the build file runs it a second time under `check_design.py --printed-by`,
as the starter's does. Green when the build's tests pass, `tools/check_trace.py` finds a test for
every requirement and unit, and the planned parts are planned no longer. Chapter 6.

**7. A review.** Four agents with one question each, two verifiers, one page. Use
`tools/review_briefs.md`. Decide what the page asks, and close each finding by a pull
request. Chapter 7.

**8. The plan and a baseline.** Write the plan once the first component has shown you what
a work product costs you, and before the second. Then record the baseline, and add both checks to the workflow and a
row for baselines to the budget table. Green when `tools/check_plan.py` and
`tools/check_baseline.py` pass. Chapter 8.

This book's example took the steps in this order with one exception, which it regrets: the
plan came last.

## What to resist

- **Starting with the tools.** Step 1 needs two checks. Add each of the others in the step
  that first needs it, or you will spend a week making checks pass on empty folders.
- **Accepting requirements before a design.** Of this example's fourteen, one was restated and
  one added after a model ran, and two more were restated after a review.
- **A second component before the first is baselined.** The first one teaches you your
  budgets.
- **Raising a budget because a page is over it.** Cut the page, or split the work product.
  If the budget is truly wrong, change it in the plan, where you will see yourself do it.
- **Reading what a check holds.** The time is yours to spend where no check reaches, and
  every chapter ends with that list.

## What you should have at the end

A repository in which each of these is true, and each is checked on every pull request:

- every requirement has a part, a unit and a test that passed;
- every number a requirement or design states is printed by something that runs;
- every file of code belongs to one part, and includes only what the model allows;
- every accepted requirement is the text you accepted;
- every work product is short enough to read in one sitting;
- and one record says which versions of all of these belong together.

What you will not have is anything that decides for you. The method's whole purpose is that
what reaches you is small enough to decide well.
