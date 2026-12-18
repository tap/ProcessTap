<!-- Copyright 2026 Timothy Place -->

# Appendix A: the mapping to Automotive SPICE

This appendix gathers the tables that end chapters 3 to 9 into one, for the reader who starts
from the standard. Every practice named here was read in the standard's text, version 4.0 of
2023-11-29, and `docs/aspice-mapping-draft.md` gives the page for each. Two cautions stand
over all of it. An assessor has not read this mapping. And the VDA's *Guidelines*, which
assessors use to rate, were not consulted.

A level is rated for a process in an assessed project. A method supplies evidence, and what
follows is where the example keeps it.

## The six software processes, at level 1

| Process | What it asks, in short | Where the evidence is | Chapter |
|---|---|---|---|
| SWE.1 Software Requirements Analysis | Specify, structure and analyse the requirements, and their impact on the operating environment | `example/requirements/monitor.sdoc`: WHEN, THEN and rationale; `KIND`; the requirements on the interrupt, memory and threads; `example/needs.md` for the trace upward | 3 |
| SWE.2 Software Architectural Design | Static and dynamic aspects, analysed, traced to the requirements | `example/model/monitor.sysml`: parts, ports, connections, threads, messages, `satisfy` lines; `tools/check_model.py` | 4 |
| SWE.3 Software Detailed Design and Unit Construction | Static and dynamic aspects of each unit; the units built consistent with it | `example/design/`: units, their models and numbers; `example/include/monitor/`; `tools/check_design.py` | 5 |
| SWE.4 Software Unit Verification | Measures specified, selected, performed; results recorded | The programs that print each unit's numbers; markers naming units; the trace with results | 6 |
| SWE.5 Software Component Verification and Integration Verification | The components verified and the elements integrated and verified | Each part's tests, derived through its units (`check_trace.py --tables`); `threads_stress.cpp`, plain and under the thread sanitizer | 6 |
| SWE.6 Software Verification | The integrated software verified against the requirements | Every requirement's row in the trace; the allocator scan | 6 |

Each of the six ends with two practices of the same name. *Ensure consistency and establish
bidirectional traceability* is met by links a check holds in both directions: requirement to
part, part to unit, unit and requirement to test. *Communicate*, or for verification *summarize
and communicate results*, is met by the pull request and the table on each CI run's page.

SWE.1's traceability is to system requirements. The example has no system above it, and
traces its requirements to four stakeholder needs, as the standard allows for software-only
development (SWE.1.BP5, note 12). Two places where the example has nothing, each said in its
chapter:

- SWE.5 asks for an integration sequence. Five headers are joined once.
- The verification processes ask for a selection with regression criteria. The example runs
  everything on every change.

## Level 2

Level 2 needs level 1's attribute rated Fully and the two below rated Largely or Fully. They
are rated for each process, and one page may serve several.

| Practice | What it asks, in short | Where the evidence is | Chapter |
|---|---|---|---|
| GP 2.1.1 | Objectives, and a strategy | `example/plan.md`, sections 1 and 3 | 8 |
| GP 2.1.2 | Work packages, with estimates | Section 6 | 8 |
| GP 2.1.3, 2.1.4 | Resources and responsibilities, determined and made available | Sections 2 and 4; `CLAUDE.md` | 8, 9 |
| GP 2.1.5 | Monitor against the plan, and adjust | Section 7; the actuals | 8 |
| GP 2.1.6 | The parties and their communication | Section 2; pull requests; `example/decisions.md` | 9 |
| GP 2.2.1 | What a work product must contain; review and approval criteria | `budgets.toml`; the fixed sections each check enforces | 8 |
| GP 2.2.2, 2.2.3 | Storage and control; versions and baselines | Section 5; git; `example/baselines/` and `tools/check_baseline.py` | 8 |
| GP 2.2.4 | Review against the criteria, and resolve | `example/reviews/` | 7 |

## The supporting processes the evidence comes from

The standard derives a process's level from that process's own ratings, and says evidence
"can also be originated from other processes". It states no rule that ties level 2 of a
software process to a rating of these. They are where level 2's evidence is made.

| Process | In the example | Chapter |
|---|---|---|
| SUP.1 Quality Assurance | The review page; the maintainer as the independent party | 7, 9 |
| SUP.8 Configuration Management | The baseline's record, its list of items and its status line | 8 |
| SUP.9 Problem Resolution Management | Findings R1 to R17 and what closed each | 7 |
| SUP.10 Change Request Management | Decisions D-001 to D-005, with fingerprints | 7 |
| MAN.3 Project Management | Not claimed. The plan covers six processes and has no scope, feasibility or risks | 8 |

## Where the evidence is thinnest

An assessor's time is short too, so here are the weak points in one list.

1. Independence of quality assurance rests on one person, and the reviewers are agents.
2. Qualification of those doing the work has no answer for an agent.
3. Nothing has yet been monitored against an estimate.
4. The baseline's results came from the writer's machine.
5. The main branch is not protected.
6. The plan has an order of work and no dates.

## If you are assessed against 3.1

The method does not change. The vocabulary and a few expectations do. These are differences
found by comparing the two texts, version 3.1 being that of 2017-11-01; the standard does not
itemise them itself.

| Topic | 3.1 | 4.0 |
|---|---|---|
| SWE.5 | Software Integration and Integration Test | Software Component Verification and Integration Verification |
| SWE.6 | Software Qualification Test | Software Verification |
| The word | Test, test specification, test result | Verification measure, verification results: a review or an analysis counts |
| Traceability and consistency | Two base practices in each process | One |
| A strategy | A base practice of SWE.4, SWE.5 and SWE.6 and of SUP.1, 8, 9 and 10, so asked at level 1 | Asked by GP 2.1.1, at level 2 |
| Verification criteria | SWE.1.BP5, developed with the requirements | No such practice |
| Review records | Listed for SWE.2 to SWE.6 at level 1 | Listed at level 2 only |
| Independence of quality assurance | Asked within the strategy practice, SUP.1.BP1 | A practice of its own, SUP.1.BP1 |
| What the assessor looks at | Work products | Information items, with "no 1:1 relationship" to your work products |
| SUP.2 Verification, SUP.4 Joint Review, SUP.7 Documentation | Present | Absent |

Three of these matter in practice. Under 3.1 you owe a written test strategy and review
records at level 1, so the plan's measures table and the review page are needed even for the
lower level. Under 3.1 each requirement is expected to carry verification criteria; a THEN
with a number, and the test that cites it, are that. And 3.1's assessor will say "test" where
this book says "verification measure". The allocator scan and the review are still evidence,
but expect to explain why an analysis stands where a test was expected.
