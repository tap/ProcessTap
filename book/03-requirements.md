<!-- Copyright 2026 Timothy Place -->

# Requirements

A requirement is the first thing you are asked to decide and the thing everything else is held
against, so it is where your attention is worth most. Look at each requirement's three
sentences and at its kind. Leave to the checks that it is well formed, that a part answers it
and that a test runs for it.

## One requirement, whole

Look at this one closely. The other thirteen have the same shape, and once you can read one
you can read the file.

```text
[REQUIREMENT]
UID: MON-003
TITLE: The return
KIND: Promise
STATUS: Accepted
WHEN: A 1 kHz sine at its steady reading is removed.
THEN: >>>
The reading falls 24 dB in 2.8 s within 0.3 s, at a constant rate: each 6 dB of the fall takes
0.7 s within 0.1 s.
<<<
RATIONALE: >>>
A slow return lets the eye catch a peak. The 24 dB in 2.8 s is the standard's (3.10), which asks
that the speed be "approximately constant"; the 0.1 s is this project's own measure of that.
<<<
```

It is from `example/requirements/monitor.sdoc`. The format is StrictDoc's, a plain text format
for requirements with an open tool that parses it and renders it as web pages. You need to know
only that each field is a name, a colon and a value, and that `>>>` and `<<<` enclose a value
of more than one line.

A requirement alone is not a file StrictDoc will parse. The file opens with a head that names
the document and the grammar its fields come from:

```text
[DOCUMENT]
TITLE: The signal level monitor

[GRAMMAR]
IMPORT_FROM_FILE: monitor.sgra
```

The grammar file sits beside it. `starter/requirements/` has the smallest whole pair, two
requirements and the grammar, to copy.

Three of the fields are sentences, and each has one job.

**WHEN** is a situation somebody outside the software can bring about: a signal arrives, a
thread asks, time passes. It names no function and no variable. If you cannot imagine setting
up the WHEN on a bench, the requirement is about the implementation, and it belongs in the
design.

**THEN** is what can be observed afterwards, with its numbers and their tolerances. "Falls
quickly" is not a THEN. "24 dB in 2.8 s within 0.3 s" is, because a test can say yes or no to
it.

**RATIONALE** says why, and where each number came from. Here two come from a published
standard, cited by clause, and one is marked "this project's own". That mark matters to you
more than any other word in the file. A number from a standard is checked once against the
standard. A number of the project's own is a choice, somebody made it, and you are the one
accepting it. An agent drafting requirements will produce plausible tolerances without being
asked; the rule that every figure names its source is what makes each of them visible as a
choice.

## Promises and limits

Look at the `KIND` of each requirement as you read. A Limit is the kind most projects never
write, and the kind this method leans on.

A **Promise** says what the software does. Ten of the monitor's fourteen are promises. A
**Limit** says where a promise stops, and four are limits:

| Limit | What it admits |
|---|---|
| MON-011 Blocks lost | If the measuring thread is held for more than 8 ms, blocks are dropped and counted |
| MON-012 Not a peak detector | A transient shorter than 0.5 ms reads more than 12.5 dB low, a burst of a sine more than 15; this is not an overload detector |
| MON-013 Low levels | Below 60 dB under full scale the reading is within 1 dB, not 0.1 |
| MON-014 A sine locked to the clock | Within a few hertz of 6, 8, 12 or 16 kHz a sine can read up to 3.0 dB low |

Every piece of software has such edges. Usually they live in a developer's head, a code
comment or a closed ticket, and the user finds them. Written as requirements they get the same
treatment as a promise: a part answers each, a test holds each, and you accept each knowingly.
MON-012 is there so that nobody fits this meter where an overload detector is needed.

A limit also keeps a promise honest. Without MON-014, the promise MON-004 would say that every
sine from 31.5 Hz to 16 kHz reads within 0.3 dB, and that would be false at four frequencies.
The promise now ends by naming the limit.

## How a limit was found

Look at the order of events here. It is rule 4 of chapter 1, design before code, seen from the
requirements' side.

When the fourteen were first drafted there were thirteen. MON-013 said that a quiet sine reads
"within 1 dB", and its rationale said the figure was provisional until the design measured it.
MON-014 did not exist.

The design of the arithmetic came next, and a design in this method carries a model that runs
(chapter 5). The model measured low levels at every whole decibel and found the error far
smaller than 1 dB down to 60 dB below full scale, and close to 1 dB only beyond that. It also
swept MON-004's sines across sixteen phases against the sample clock and found something
nobody had asked about: at 12 kHz the reading could be 2.81 dB low, because a sine at exactly a
quarter of the sample rate is sampled at the same four points of every cycle.

That came to the maintainer as a question with a recommendation. A filter that raises the
sample rate would remove the effect and be paid for in every block; the promise could be
narrowed; or the design could stay and the limit be stated. The maintainer chose to state the
limit, and then to restate MON-013 with the measured figures. Both changes are in the file's history
(`git log -p --follow example/requirements/monitor.sdoc`), each a commit of its own that a
pull request carried.

No code existed when this happened. The question cost one page of a design and two short
decisions. Found after release, the same fact would have been a defect report against a
promise.

## The words before the first requirement

Look at the file's opening paragraph once. It is short, and every requirement after it depends
on it.

The file opens with a preamble that defines its terms: *full scale*, a *reading*, the *steady
reading*, the *floor*, a *period*. It fixes the sample format and rate, and names the standard
the figures come from. Each requirement can then be two or three lines, because none has to
say again what a reading is.

This is also where the requirements are structured. The monitor is one component with fourteen
requirements, so one file with one preamble is structure enough. A larger product has a file
for each component, each under the same budget.

## What the checks hold

Leave these to CI. Look at them once so you know what a green result covers.

**The grammar.** `example/requirements/monitor.sgra` lists the fields a requirement must have, and says that `KIND`
is one of Promise and Limit and `STATUS` one of Proposed and Accepted. StrictDoc refuses a
requirement with no rationale, or with a kind the grammar does not name.

% holds 1,495: python3 tools/check_budgets.py :: monitor\.sdoc: (\d+) of
**The budget.** The file is held to 1,500 words and stands at 1,495
(`python3 tools/check_budgets.py`). That is about a hundred words a requirement, preamble
included. An agent asked to "write the requirements" for this monitor will readily produce
sixty; the budget is what makes it choose the fourteen that matter and makes you the judge of
which those are.

**A part answers it.** The model says which part satisfies each requirement, and
`check_model.py` fails when a requirement has none or the model names one that is not in the
file. Chapter 4 covers this.

**A test runs for it.** `check_trace.py` requires that every requirement, promise or limit, is
named by a test, that the build compiles that test, and that the test is called. Remove the
marker for MON-003 from the test that holds it and the check says:

```text
check_trace: MON-003 (Promise: The return) has no test
```

**Its numbers are a test's numbers.** Rule 3 of chapter 1 says a number a requirement quotes
is a number a test asserts. The chain that holds it has three links. The design's model prints
a line for each figure, with the measured value and the allowed range. The code's test prints
the same lines from the compiled code. A check fails when a line the code prints is not a line
of the design. So MON-014's "3.0 dB at 12 kHz" is a bound, the design's page shows the measured
-2.81, and a change that moves the measurement by a hundredth of a decibel fails CI even while
it stays inside the bound. A limit's rationale says the figures are the design's, and the
design's page names how each was measured: at each whole decibel, over sixteen phases.

## What no check holds

Look here as closely as at the requirements themselves.

- **Whether the fourteen are the right fourteen.** No check knows that a user also needed a
  peak hold, or did not need the return at all.
- **Whether a WHEN can really be set up from outside.** The grammar holds that the field is
  there. It does not read the sentence.
- **Whether a number marked as the standard's is the standard's.** The clause is cited so that
  a person can compare it with the standard, once.
- **Whether a rationale is true.** "No display shows more" is a claim about the world.
- **Acceptance.** Each requirement carries `STATUS: Proposed` until a decision accepts it.
  The example's fourteen were Proposed while the designs, the code and the tests were written,
  and were accepted together afterwards (`example/decisions.md`, D-003). A check holds that
  what is marked Accepted is the text that was accepted, and can refuse a release while one is
  Proposed; it cannot accept one. Chapter 7 covers how the decision is made and recorded.

## What an assessor looks for

Look at this section if you will be assessed. It says where in the repository the evidence for
each practice is, and where the method gives none.

Automotive SPICE 4.0's Software Requirements Analysis, SWE.1, has six base practices.

| Practice | Where the evidence is |
|---|---|
| BP1 Specify software requirements | `monitor.sdoc`: each requirement with its WHEN, THEN and rationale |
| BP2 Structure software requirements | A file for each component, its preamble, and `KIND` |
| BP3 Analyze software requirements | The rationales; the references from one requirement to another; the design's model, which showed what was feasible and changed MON-013 and added MON-014 |
| BP4 Analyze the impact on the operating environment | The requirements on the surroundings: MON-009, MON-010 and MON-011, on the interrupt, the memory and a held thread |
| BP5 Ensure consistency and establish bidirectional traceability | `example/needs.md`: four stakeholder needs, each answered by requirements; `tools/check_trace.py` holds the links both ways |
| BP6 Communicate agreed software requirements | The pull request that carried them, and the pages StrictDoc renders |

Four remarks keep this honest.

BP5 is about the link upward, between software requirements and the system's requirements and
architecture. The example has no system above it. For software-only development the standard
says that traceability "can be ensured between stakeholder requirements and software
requirements" (BP5, note 12), and the example's stakeholder is the maintainer. So
:::{figure} figures/needs.svg
:alt: Four stakeholder needs on the left, joined to the fourteen requirements that answer them.

Each need and the requirements that answer it. A requirement with no line to a need fails the check, and so does a need with no line.
:::

`example/needs.md` states four needs without numbers, each with the requirements that answer
it, and the check fails on a need with no requirement and on a requirement with no need. The
first version of this chapter said there was nothing to trace to; a review found the note. A
project with a system level instead adds a relation from each requirement to its parent,
which the grammar already allows. The links downward, to parts, units and tests, belong to
the practices of the next chapters.

BP2 also asks that requirements are prioritized, for instance by release. The example has one
release and does not.

BP3 asks that the analysis support the project's estimates. The standard's note that
feasibility can be evaluated by prototyping describes the design's model well; estimates are
chapter 8's subject.

BP6 says *agreed*. The agreement is the decision that accepted the fourteen, D-003, and the
merge of the pull request that carried it. Communication beyond the one person who decides is
something the example has no need of and so does not show.

Version 3.1 had a further practice, to develop verification criteria for each requirement, and
4.0 has none. A THEN with its tolerance is such a criterion, so a project assessed against 3.1
already has it. The appendix gives the standard's page for each row.

The next chapter takes the model: the parts, and the check that holds them against the tree.
