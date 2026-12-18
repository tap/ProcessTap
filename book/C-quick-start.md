<!-- Copyright 2026 Timothy Place -->

# Appendix C: a quick start

This is the order in which to bring the method into a repository of your own. Each step ends
with a check that is green, and each is one pull request, so you can stop after any of them
and keep what you have. If the code exists already, read chapter 10 first: its order differs.

## Before anything: what you copy, and what you change

Copy `tools/`, `budgets.toml` and `.github/workflows/gates.yml`. The checks are one file each
with no dependency, and each names the paths it reads in a few constants at its head. This
repository keeps its work products under `example/`. Yours will not:

```sh
grep -n '^[A-Z_]* = "' tools/check_*.py
```

Change those to your paths, and `HOLDER` in `tools/check_banners.py` to your copyright line.
Then run the tools' own tests, which use no path of yours and should pass untouched:

```sh
python3 -m unittest discover -s tools/tests
```

## The steps

**1. The brief, the budgets and the branch.** Write your `CLAUDE.md`: who decides, the
budgets, that numbers come with commands, that everything arrives by pull request, and that
each pull request's description opens with what to read. Give it a budget. Give every
Markdown file a row in `budgets.toml`. Protect the main branch so that only you merge. Green
when `tools/check_budgets.py` and `tools/check_banners.py` pass. Chapters 2 and 9.

**2. Requirements for one component.** Choose a component small enough to finish. Write its
requirements as WHEN and THEN with a rationale, each a Promise or a Limit, all Proposed. Do
not accept them yet. Green when StrictDoc exports them. Chapter 3.

**3. The model, with planned parts.** Name the parts, the files each will own, what may
depend on what, and which requirement each satisfies. Mark the parts planned if there is no
code. Green when `tools/check_model.py` passes. Chapter 4.

**4. One design, before its code.** Units first, each with a small model in the page that
prints its numbers. Expect the model to contradict a requirement or two. That is the step
working: restate the requirement now, while it costs a sentence. Green when
`tools/check_design.py` passes. Chapter 5.

**5. Accept the requirements.** Now that a design has tested them, accept them in one
decision entry with their fingerprints. Green when `tools/check_decisions.py` passes.
Chapter 7.

**6. Code and tests.** Each test names the requirement or unit it holds, and prints the
design's lines. Green when the build's tests pass, `tools/check_trace.py` finds a test for
every requirement and unit, and the planned parts are planned no longer. Chapter 6.

**7. A review.** Four agents with one question each, two verifiers, one page. Use
`tools/review_briefs.md`. Decide what the page asks, and close each finding by a pull
request. Chapter 7.

**8. The plan and a baseline.** Write the plan once the first component has shown you what
a work product costs you, and before the second. Then record the baseline. Green when
`tools/check_plan.py` and `tools/check_baseline.py` pass. Chapter 8.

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
