<!-- Copyright 2026 Timothy Place -->

# The scarce resource

When agents write most of the text, the scarce resource is the attention of the person who
decides. So every work product is sized and shaped for a human to review, and CI holds it
against its neighbours so the human does not have to.

That sentence is the book. A *work product* here is anything the project writes and keeps: a
requirement, an architecture model, a design, a test, a review record. This chapter asks you to
look at one case and five rules. It leaves nothing to a check yet, because the checks come in
the chapters that follow.

## The case that taught it

Look at the sizes and the counts in this section. They are what one maintainer was asked to
read, and what the checks reported while they were not reading.

The case is catenae, an audio signal processing library in C++ for embedded targets. One
maintainer decides; agents wrote most of its requirements, designs, tests and records. The
project piloted the method this book describes: an architecture model, executable
design documents, and a trace from requirements to tests. On 2026-12-16 the pilot was reviewed.
Four things in that review taught the thesis.

**A design nobody could review.** The detailed design of one filter ran to 41,764 words. A
detailed design exists to describe *units*: the smallest pieces of the software that are
designed and verified on their own. A unit is whatever the code and its tests name as one
thing, which need not be one function or one file (chapter 5). This design had 17
of them. They were 7 % of the document and came last. Beside it stood a second design of 8,955
words, written from the code with its units first, and the reviewers found that one usable. The
review's verdict on the long one was that it was "overwhelming for reasons of shape, not
tooling".

**A model that said nothing was wrong.** The architecture model is a text file that names the
library's parts, the files each part owns and what each may depend on. A script checks it in
CI. At the review the model was stale against the code: it described one filter with three
parameters where the code had four, and it lacked two kinds of port the code had. The script
reported 0 failures. The model also covered about a quarter of the library. Of 184 files it
could have owned, 136 were owned by no part, and the diagrams drawn from it presented the slice
as the whole.

**Requirements that quoted numbers no test held.** A reviewer changed one fixed-point value in
a filter from rounding to truncating. All 178 of that filter's tests passed. The change moved
two numbers that a requirement quoted; one went from -81.3 dB to -83.2 dB while the test
asserted only that it stayed at or below -76.0. A sweep of the whole library followed. A Limit is
catenae's kind of requirement that states where a promise stops, and the pull request that
acted on the sweep records its result: it "read all 143 Limits and found 51 whose quoted
figures their tests held only under a looser bound, or not at all"
(`gh api repos/tap/catenae/pulls/117 --jq .body`). For each of the 51, a figure the
requirement quoted could move while CI stayed green.

**A record longer than the product.** The pilot's own process record, its plans, findings,
audits and responses, was 66,409 words.

:::{figure} figures/words.svg
:alt: Four bars of words: the pilot's record, the converted design, the design written from the code, and this book's example.

Three lengths from catenae, and under them what the maintainer of this book's example reads
for the whole of it. The last bar is counted from the example each time the figure is drawn.
:::

None of this was carelessness. Each document was correct when it was written, and each was
written quickly, because writing had become cheap. Reading had not. The maintainer could not
read 41,764 words closely enough to see that the design's units were thin, could not compare a
model with a tree of files by eye, and could not re-measure 143 limits. The pilot found no
defect in the library's code. What it did find came from people writing a design down and
reviewing it: one requirement that claimed too much, and two tests made stronger.

## The thesis

Look at where your own attention goes in a week of reviews. The thesis says most of it should
go to choices, and the rest should be work a check does for you.

The thesis has two halves, and each answers one failure in the case.

The first half is about size and shape. If you are the one who approves a work product, its
length is a cost you pay, and an agent that writes it pays nothing. So the limit on a work
product is set by what one person reviews in one sitting, and its order puts first what the
reviewer must judge. A work product that exceeds the limit is cut. Asking for more attention is
not an option, because there is no more.

The second half is about consistency. A requirement, the model, a design, the code and the
tests each say something about the same software, and they drift apart. A person can find the
drift by reading all five side by side, and nobody does that twice. A check can do it on every
change. So each work product is text in the repository, in a form a script can read, and CI
compares it with the ones beside it.

What remains for you is what only a person can do: decide what the software must do, choose
between designs, and accept or refuse a limit.

## Five consequences

Look at the first sentence of each rule: it says what the rule does with your attention. The
checks that enforce the rules are the subject of later chapters, and you may leave them until
then.

**1. Shape and budget.** Attention is sized. Every work product has a fixed order and a limit
in words. The evidence is the two designs above: 41,764 words with the units last could not be
reviewed, and 8,955 words with the units first could. The maintainer's decision after the
review was to rewrite the long one in the short one's shape, at about 9,000 words at most. This
book holds itself to the same rule: a chapter is at most 2,500 words.

**2. Neighbours.** Attention is not spent on consistency. A work product is compared by a check
with the ones beside it, and what no check reads goes stale. Catenae's model went stale
because no check compared a part with the parameters and ports of its code, and its
diagrams misled because no check asked whether every file had an owner. A check that reports 0
failures tells you only about what it reads.

**3. A document states only what a check holds.** Attention is not spent on re-measuring. A
number a requirement quotes is a number a test asserts. Where that is not so, the number is
marked as a measurement and the requirement keeps only the bound. The evidence is the sweep: 51
Limits of 143, and one changed rounding that 178 tests let through.

**4. Model and design before code.** Attention goes where it is cheapest. A question costs
least before the code exists. In the pilot, a reviewer modelled a part that had not yet been
designed, and doing so raised about 15 questions that the existing design note did not answer.
One was a conflict with a rule the project had already settled. The same review is candid about
the limits of this: about a third of the questions came from the modelling tool's own rules,
and a careful design in prose might have reached the others. For code that already exists the
model comes afterwards, and chapter 10 says what that cost.

**5. Adversarial review, one page of decisions.** Attention goes to choices. Agents review
agents, a second set of agents tries to refute what the first set found, and you read the
findings that survive and a page of choices. The pilot's review worked this way: six reviewers,
each with one lens and no sight of the others, and two verifiers who reproduced each major
finding before it was kept. It ended in one page of choices, which the maintainer made the same
day. One of them was to stop producing the 66,409-word kind of record and keep the page.

One measure runs through the book so that these rules can be judged: the words and the minutes
the decider spent on each work product.

## What the book claims about Automotive SPICE

Look closely at this section if someone will ask you for a rating. The claim is narrow, and you
should not leave it to a summary.

Automotive SPICE, ASPICE for short, is a process assessment model published by VDA QMC. An
assessor uses it to rate how a project carries out each of a set of named processes. This book
follows version 4.0 and covers its six software engineering processes: Software Requirements
Analysis (SWE.1), Software Architectural Design (SWE.2), Software Detailed Design and Unit
Construction (SWE.3), Software Unit Verification (SWE.4), Software Component Verification and
Integration Verification (SWE.5) and Software Verification (SWE.6). Version 4.0 speaks of
*verification measures*, of which a test is one kind and a review or an analysis another, and
the book does the same.

A *capability level* is a rating of how well one process is carried out. Level 1 asks that the
process achieves its purpose. Level 2 adds that the process has objectives and a strategy, is
planned and monitored, has its resources and the interfaces between the parties managed, and
that each work product has stated requirements, is reviewed, and is stored and controlled.

The book claims this much: a repository kept by its method holds evidence an assessor can use
when rating those six processes at capability level 2. It claims no more, for three reasons.

- A level is rated for a process in an assessed project. A method supplies evidence. It does
  not hold a level, and nothing here is a certificate.
- The standard separates what the project produces, its work products, from the *information
  items* an assessor looks for, and says there is no one-to-one relationship between them. Its
  indicators "are not intended to be regarded as a mandatory set of checklists". An assessor
  judges; the mapping in the appendix shows where to look.
- That mapping was checked against the standard's text, page by page. An assessor has not read
  it, and it has not been checked against the VDA Guidelines.

The fifth rule needs one more remark. The standard asks that quality assurance be independent,
with "no self-monitoring". Agents reviewing agents do not meet that alone. The person who
decides is the independent party, and the book says how the repository shows it.

Out of scope are system and hardware engineering, acquisition, functional safety claims, tool
qualification, and languages other than C and C++. With no system above the software, its
requirements come from its stakeholders, which the standard allows for software-only
development.

## The example and the rest of the book

Look at the example whole; it is small enough. Leave catenae to chapter 10, where its record is
the evidence.

The book builds one example in its own order: a signal level monitor. Samples arrive from an
interrupt through a lock-free queue, pass through a weighting filter and a meter, and the level
is reported through a mailbox to another thread. It is a few hundred lines, and it has
requirements with numbers, interfaces between parts, one design about concurrency and one about
arithmetic.

Chapter 2 shows the repository at a glance: the example, the tools and the gates in CI.
Chapters 3 to 6 take one work product each, in the order they are written: requirements, the
architecture model, the detailed design and verification. Chapter 7 covers reviews, decisions
and change, and chapter 8 the plans and baselines that level 2 asks for. Chapter 9 is about
working with agents: who writes, who reviews and who decides. Chapter 10 is the catenae case in
full and what retrofitting cost; its evidence is the `architecture` branch of `tap/catenae`,
frozen at commit `058bd02`.
