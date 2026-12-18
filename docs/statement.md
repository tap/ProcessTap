<!-- Copyright 2026 Timothy Place -->

# ProcessTap on one page

## The thesis

**When agents write most of the text, the scarce resource is the attention of the person who
decides. So every work product is sized and shaped for a human to review, and CI holds it
against its neighbours so the human does not have to.**

Everything else in the book is that sentence applied to one work product at a time. Each chapter
opens by asking what the decider must look at, for how long, and what they may leave to a check.

## What it is

A short book, a set of tools and one worked example. Together they show how to write
requirements, an architecture and above all a detailed design that people read, and that give
an Automotive SPICE assessor the evidence capability level 2 asks for, kept as text in one
repository. A level is rated for a process in an assessed project: a method supplies evidence,
and the book claims no more.

## Who reads it

The lead who decides: an engineering lead or maintainer on an embedded C or C++ project that
needs ASPICE evidence, where agents write most of the text and they review it. They know git, CI
and their language. They do not know ASPICE's text, SysML, StrictDoc or MyST.

## What the reader can do afterwards

Set up a repository in which they read a page where they used to read a document, and trust the
rest to checks that fail when requirements, model, design, code and tests drift apart. Show an
assessor, from that repository alone, the evidence each practice asks for.

## What follows from the thesis

Each rule spends the decider's attention where only a person will do, and gives the rest to CI.

1. **Shape and budget (attention is sized).** Every work product has a fixed order and a limit
   in words, set by what one person reviews in one sitting. A 41,000-word design was
   unreviewable; a 9,000-word one with its units first was not.
2. **Neighbours (attention is not spent on consistency).** A work product is text in the
   repository, and a check compares it with the ones beside it. What no check reads goes stale:
   catenae's model did, within weeks.
3. **A document states only what a check holds (attention is not spent on re-measuring).** A
   number a requirement quotes is a number a test asserts. Catenae's sweep found 51 Limits of
   143 where that was not so.
4. **Model and design before code (attention goes where it is cheapest).** A question costs
   least before the code exists. Existing code is modelled afterwards, and the book says what
   that costs.
5. **Adversarial review, one page of decisions (attention goes to choices).** Agents review
   agents; the decider reads findings that survived a verifier, and a page of choices. The
   standard asks that quality assurance be independent, with "no self-monitoring" (SUP.1): the
   person who decides is that independent party, and the book says how it shows.

Every claim about cost or detection carries a measurement and the command that reproduces it,
from the example's log or from catenae's record. One measure runs through the book: the words
and minutes the decider spent on each work product.

## Scope

In scope: Automotive SPICE 4.0's software processes, SWE.1 to SWE.6, by the standard's names:
requirements analysis, architectural design, detailed design and unit construction, unit
verification, component and integration verification, and software verification. The book
speaks of verification measures, as 4.0 does: a test is one kind, a review or an analysis
another. With no system above it, the software's requirements come from its stakeholders
(SWE.1.BP1, note 3) and are traced to their needs (SWE.1.BP5, note 12).

Level 2 asks that each process has objectives and a strategy, is planned and monitored, has its
resources and its interfaces between the parties managed, and that each work product has stated
requirements, is reviewed, and is stored and controlled. The book shows the least that gives
that evidence, and what it uses of quality assurance (SUP.1), configuration management (SUP.8),
problem resolution (SUP.9), change requests (SUP.10) and project management (MAN.3); the
standard does not itself tie level 2 to rating them. An appendix says where 3.1 differs.

Out of scope: system and hardware engineering, acquisition, functional safety claims, tool
qualification, and languages other than C and C++.

`docs/aspice-mapping-draft.md` is the mapping, checked against the standard's text with a page
for every row. An assessor has not read it, and the VDA Guidelines have not been checked.

## The three parts of the repository

- **The book**, in MyST, built by the tools it describes and held to its own budgets. About ten
  chapters of 2,500 words.
- **The tools**, lifted from catenae and made to work on any C or C++ repository: the
  requirements trace, the model check and its views, the design notebooks with their units, the
  budgets, the allocator scan, the review and decision templates, and the CI workflows. The
  model layer stays tool-neutral: textual SysML v2 in git, checked by a pinned open tool.
- **The example**, new, built in the book's order, with the decider's time logged at each step.

## The example

A signal level monitor of four parts, in C++17. Samples arrive from an interrupt through a lock-free
queue; a weighting filter and a meter with attack and release measure them; a mailbox reports
the level to another thread. A few hundred lines, cribbed from catenae's `handoff`, `biquad`,
`ppm_meter` and `mailbox`. It is small enough to read whole and still has requirements with
numbers, interfaces between parts, one design about concurrency and one about arithmetic.

## Chapters

1. The scarce resource: the thesis, and what follows from it
2. The repository at a glance: the example, the tools, the gates
3. Requirements: when, then, why; limits; the trace
4. Architecture: a structural model, planned parts first, checked against the code
5. Detailed design: the design notebook, its units, its shape and budget
6. Verification: tests that cite units and requirements; pinned numbers; results on the site
7. Reviews, decisions and change
8. Plans and baselines: what level 2 asks, and the least that meets it
9. Working with agents: who writes, who reviews, who decides
10. Retrofitting: the catenae case study and what it cost (its evidence is `tap/catenae`'s
    `architecture` branch, frozen at commit `058bd02`)

Appendices: the ASPICE mapping (4.0, with 3.1's differences), the tools' pinned versions and
fallbacks, and a quick start.

## Settled on 2026-12-16

The reader, ASPICE 4.0 with notes on 3.1, the level monitor, C and C++ only, a new repository
under `tap/`, and no licence chosen yet (a banner only, as in catenae).

## Still open

- The repository's name. The maintainer creates it and attaches it to a session.
- The licence, before anything is published.
- Which assessor reads the ASPICE mapping, and a check of it against the VDA Guidelines.
