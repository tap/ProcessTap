<!-- Copyright 2026 Timothy Place -->

# Retrofitting: the catenae case

The example in this book was written in the method's order: requirements, model, design, code.
Most readers have the code already. This chapter is about what happened when the method was
fitted to a library that existed, and it is the least comfortable chapter, because the attempt
was stopped. Look at the review's table of what each part gave, and at the list of where the
cost came from. Leave the record behind them, 66,409 words, which is itself one of the findings.

Nearly everything here is from one commit of `tap/catenae`, `058bd02` on its `architecture`
branch. What followed the freeze, the sweep of every Limit and the pull requests that acted
on it, is on catenae's main branch. The commit's two chief pages:

```sh
git show 058bd02:docs/audits/2026-12-16-architecture-pilot.md            # the review
git show 058bd02:docs/audits/2026-12-16-architecture-pilot-response.md   # the freeze
```

A figure below is the review's unless a command stands beside it.

## What was fitted to what

Look at the size of the library first, because it set the cost.

Catenae is an audio library in C++17 for embedded targets. At the frozen commit it had 816
requirements in 106 documents, each cited by tests, and a full CI:

```sh
git ls-tree -r --name-only 058bd02 requirements | grep '\.sdoc$' \
  | while read f; do git show 058bd02:$f; done | grep -c '^UID:'
```

So requirements and their trace were there already. The pilot added the rest of this book's
method on a branch, in four parts:

- **Levels.** Requirements for the library as a whole above those of its components, and a
  scan of the linked image for an allocator.
- **A model.** Textual SysML, 981 lines, for a slice of the library: three families of
  components. The first commit was on 10 December.
- **Design notebooks.** Two designs with executed cells. One, of a filter, was converted from
  a design of 23,582 words that the main branch already had. The other, of what passes between
  threads, was written new from the code.
- **An interfaces prototype.** Each component's operations and parameters in the model, with
  a generated header compiled against the code.

Six days after the model's first commit the pilot was reviewed: six agents with a question
each, and two verifiers.

## What each part gave

Look at this table. It is the review's, shortened.

| Part | For understanding | For audit and trace | Cost to keep |
|---|---|---|---|
| Levels | little | real: the only test of "no heap" | low |
| Model | partial, and partly wrong | no trace from library to component yet | low in CI; rises with each rename |
| Interfaces prototype | one good sequence diagram | restates the headers | about 3.7 times the model's, per part |
| Design notebooks | the one written from the code, yes; the converted one, no | units traced to code and tests | small in CI; churn |

Three rows deserve a sentence each.

The model was stale on the very component it showcased, six days after it was written, and
its check reported 0 failures. It covered 48 of 184 files, and the diagrams did not say so.
Chapter 1 told this. The cause was not the notation. No check compared a part with its code,
and a setting, `WHOLE = False`, made every unowned file a report and not a failure, by plan
until a later step. Of the drift the review wrote "the record knew": it was written down and
left in.

The converted design grew from 23,582 words to 41,764 in the conversion. Its 17 units were 7 %
of it and came last; about 22 % was record or plan, and about 40 % was Python, all of it shown.
The design written from the code was 8,955 words with its units first, and the reviewers could
use it. Same tool, same week. The difference was the shape.

:::{figure} figures/shares.svg
:alt: Three bars, each a whole with a part marked: the converted design's words, the files the model could have owned, and the lines the branch added.

Three wholes from the review, and the part of each that the text here names. The figures are
copied into `book/sources/catenae.toml` from the review at `058bd02`; nothing in this
repository can hold them to catenae.
:::

The interfaces prototype caught, of five realistic defects, four that the compiler or the
tests caught anyway. The review recommended dropping it.

## Where the cost came from

Look at this list as the chapter's main finding. The review's sentence was that most of the
upkeep came from the pilot's own choices, not from having a model. It named the first four
below and did not rank them; the fifth is its finding on size.

- **A long-lived branch.** The review found that "merges are cheap except for renames and
  the pin": the last merge before it took three hunks. But one rename on the main branch cost about 240 lines resolved by
  hand, and a 929-line port of the prototype.
- **A pinned count.** A unit test asserted the number of things the model check reported,
  "291 reported". It failed at two merges running, for no defect.
- **Cells that read the tree.** A design's cells printed requirement titles from the
  repository. A title was reworded on the main branch, and the design's CI run failed.
- **Committed data.** Of the 61,079 lines the branch added, 60 % were generated. One file of
  sweep results was 23,232 lines.
- **The record.** Plans, findings, audits and responses came to 66,409 words, 5.7 to 1
  against the model, the levels and their page of guidance.

None of this was machine time. The model's CI job took 0.2 minutes, and the designs' about 9
job-minutes against a median of 555 for a CI run. The cost was a person's attention and an
agent's upkeep, which is the thesis seen from the other side.

## What it found

Look at what the library got for all this.

No defect in the code. The review says so in its first line. What the pilot did yield came
from writing a design down and having it reviewed: one requirement that claimed more than the
code does, and two tests made stronger. Executing the converted design also moved at least six
of its numbers, one by half, because the old page had quoted a model and the cells measured
the code. None of the six was in a requirement.

The most valuable result came from none of the four parts. A verifier, trying to refute a
claim, changed one rounding in the filter and all 178 of its tests passed, while two figures
a requirement quoted moved. That led to the sweep of every Limit that chapter 1 reports, and
to three pull requests on catenae's main branch, 114, 117 and 120, that pinned the figures or
reworded the requirements to what their tests hold. It needed no model, no notebook and no
branch. It needed an agent told to break something and see what noticed.

## What the book changed because of it

Each rule in the earlier chapters answers a row of this case.

| In catenae | In this book |
|---|---|
| 136 files of 184 owned by no part, reported and not refused | Every file has one owner from the first commit, or the check fails (chapter 4) |
| A part with no files yet failed the check, and one kind of parameter crashed it | A planned part is allowed, and listed (chapter 4) |
| A design of 41,764 words, units last | Units first, a fixed order, 2,000 words (chapter 5) |
| Cells that read requirement titles | A design's cells compute from the design alone (chapter 5) |
| A requirement quoting a figure its test only bounds | The code prints the design's lines, compared one by one (chapters 5 and 6) |
| A check pinned to "291 reported" | A check passes at 0 failures, and reports are not a category |
| 66,409 words of record | One page for a review, five lines for a decision (chapter 7) |
| Interfaces modelled operation by operation | Not in this book |

## If you have the code already

Look at this order as advice from one case, and weigh it as that.

1. **Start with the sweep.** If you have requirements with numbers, have agents sort each by
   whether a test holds its figures, and seed defects to prove it. It was the cheapest thing
   done in catenae and the only one that found requirements at risk.
2. **Add the checks that need no model.** The allocator scan stood alone, and it was the
   review's one unqualified "keep".
3. **Model ownership for the whole tree, generated from the tree.** A slice misleads. During
   the review a throwaway script computed the whole library's real layering from its
   `#include` lines in under a second, and the model had stated a layering the code breaks. Begin from that
   output and correct it, not from a blank file.
4. **Write one design from the code, units first, for the component people argue about.**
   Do not convert an old design. Conversion carried the old page's history and plans into the
   new one and added the code to them.
5. **Do it on the main branch, in small pull requests.** This is this book's advice and not
   the review's, whose seventh choice kept the branch and landed it in one pull request. On
   the main branch a rename is one change, with nothing to carry it across.
6. **Leave operations and parameters to the headers.**

## What this chapter cannot show

- **A retrofit that worked.** The review ended with ten choices. The maintainer chose to
  reshape the pilot on its branch and land it in one pull request, and on the main branch to
  pin the filter's figures and sweep every Limit. The same day they withdrew the first seven
  and froze the branch. None of the seven had been started. So of the order above only the
  sweep has been run. Catenae was, in the maintainer's words, "simultaneously useful and distracting", and
  the method went to a new small example instead.
- **The method at size.** The example here is a few hundred lines. Catenae is the only
  evidence in this book about a large codebase, and it is evidence of a first attempt.
- **Two estimates.** The reviewers put a whole-tree model at 1,500 to 2,000 lines and the
  rewrite of the long design at two days. The review marks both as unmeasured.
- **The maintainer's minutes.** Nobody logged them in catenae. The plan in chapter 8 exists
  because of that.

## What an assessor looks for

A retrofit tempts a project to generate what the standard asks for, and two findings of the
review show where that fails.

The pilot planned to link each component requirement to a library requirement by its kind,
mechanically. The standard asks for consistency and bidirectional traceability between the
architecture and the requirements (SWE.2.BP4), and its note is blunt: "Traceability alone,
e.g, the existence of links, does not necessarily mean that the information is consistent with
each other." Links made by rule are the existence of links. The maintainer's choice was to
write them by hand, only where one requirement truly refines another.

And the review listed what an assessment would miss on catenae's main branch that no model
supplies: retained baselines, since it had no tags and its test evidence expired with CI's
artifacts; a coverage target; and review records for changes to its central headers. Those
are chapters 7 and 8 of this book. For code that exists they are cheaper than a model, and an
assessor will ask for them first.

The appendices follow: the mapping to the standard, the tools' pinned versions, and a quick
start.
