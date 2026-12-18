<!-- Copyright 2026 Timothy Place -->

# Verification

By the time a test is written in this method, you have already decided what the software must
do, what its parts are and how each works. So the tests ask little of you. Look at what a
test names and what it prints. Leave to CI that every requirement has a test, that the test
ran, and what it found.

Automotive SPICE 4.0 speaks of *verification measures* where version 3.1 spoke of tests: a
test is one kind of measure, and a review or an analysis is another. The example has three
kinds, and this chapter takes them in turn.

## A test names what it verifies

Look at the comment above the function. It is the whole of the bookkeeping.

```cpp
// @relation(MON-002, MON-012, scope=function)
void bursts() {
```

The comment names requirements, units of a design, or both. `tools/check_trace.py` reads every
such comment and fails when a requirement or a unit has none, when a comment names something
that does not exist, when the function under it is never called, or when the build does not
compile the file. A test that exists and does not run is the commonest way for a trace to lie,
and the last two conditions are there for it.

There is no separate test specification to keep in step. The requirement's WHEN and THEN are
the specification of the test: the WHEN is the set-up and the THEN, with its tolerance, is the
criterion for passing. The test's opening lines say which requirement it sets up.

## A test prints, and the print is held

Look at one line a test prints. It carries two verdicts, and they are worth telling apart.

```text
  5000 Hz, 1.5 ms        -941  allowed  -1000 to   -800  holds
```

The first verdict is the last word. The reading is inside the range the requirement allows, so
the line says `holds`; outside it the line says `FAILS` and the program exits with a failure.
That is an ordinary test, and it holds the *bound*.

The second verdict is the line as a whole. The design's page prints the same line from its
model, and a check fails when the code prints a line that is not in the design. That holds the
*measured value*, -941, to the last digit.

Chapter 1 reported what happens with the first verdict alone: a changed rounding moved a figure
from -81.3 to -83.2 dB and 178 tests passed, because each asserted only a bound. With both, a
change that stays inside the bound still stops, and somebody decides whether the new value is
wanted. The test costs no more to write. It prints what it measured, where an ordinary test
would compare and stay silent.

This is the measure for units. `level_numbers.cpp` prints 88 lines and `threads_numbers.cpp`
7 (`build/level_numbers | wc -l`), and each is one of its design's.

## Threads, run for real

Look at what was run beside what. For the two parts that cross threads, a printed number is
not enough, because the defect they risk does not show on every run.

`threads_stress.cpp` runs the queue with one thread pushing 200,000 blocks and another popping
them, the mailbox likewise, and then the whole monitor with three threads as the architecture
draws them. CI builds and runs it twice: plainly, and under the thread sanitizer, a compiler
option that watches every access to memory and reports two threads touching the same place
without the ordering the code declared.

To see why both are needed, swap two lines of the queue's `push` so that it announces a block
before copying it. The plain test was run three times and failed twice. The third time it
passed. Under the sanitizer it failed every time, and said where:

```text
SUMMARY: ThreadSanitizer: data race example/include/monitor/block_queue.h:35 in
  monitor::block_queue<...>::push(...)
```

A test that passes one run in three on a defect is no gate. The sanitizer does not depend on
the unlucky interleaving happening; it sees that it could. The design had already shown the
same defect in its model, with the two lines in the wrong order kept in the page as the
alternative that fails. So the defect is refused three times over: in the design, by the test,
and by the sanitizer.

This is also the example's integration measure. The last part of the program joins all five
parts and drives them from three threads, which is the architecture's dynamic side run as
written.

## An analysis

Look at this as the example of a measure that is not a test.

MON-010 says the monitor calls no allocator, throws nothing and uses no run-time type
information. No test can show the absence of a call by running the code. So the measure reads
the compiled monitor and lists the symbols it needs from outside itself:

```text
check_no_heap: 1 objects need 1 symbols from outside: __stack_chk_fail; 0 refused
```

It is marked in the trace like a test, with `scope=file`, since there is no function to call.

## Measures that must fail

Look at the count of things that are required to fail. A measure that has never failed has not
been shown to work.

% holds 142: python3 -m unittest discover -s tools/tests :: Ran (\d+) tests
The allocator scan has a companion: a second file that does allocate, compiled and scanned in
the same build, whose test is marked as expected to fail. If the scan ever stops seeing an
allocator, that test passes and the build goes red. The designs keep their refused
alternatives with `FAILS` printed. And each of the tools has tests that seed its defect, 142 in
all (`python3 -m unittest discover -s tools/tests`).

Every example of a check's output in this book was produced the same way: the defect was put
in, the check was run, the line was copied, and the defect was taken out.

## Results

:::{figure} figures/coverage.svg
:alt: A grid of fourteen requirements against five test sources, with the number of tests in each that name the requirement.

Where each requirement is verified. Read a row to see how many kinds of test hold one requirement; MON-002 to MON-006 rest on the printed numbers alone.
:::

Look at one row. It is what an assessor asks for: a requirement, what verifies it, and what
happened.

```text
| Requirement | Kind | Part | Unit | Test | Result |
| MON-002 Bursts | Promise | Meter | MON-U02 | level_numbers.cpp: bursts() | passed |
```

`ctest` writes a report of the run, and `check_trace.py --table --results` joins it to the
trace. CI puts the table of fourteen rows on the page of every run, whether the tests passed
or not, and the check fails when a requirement's test failed or was not in the run. So for any
commit there is one page that says what was verified and with what result.

A result is recorded for a test program and not for each function in it. `bursts()` passed
because `level_numbers` and the comparison of its lines with the design both did.

## What no check holds

Look here closely; this list is where a green page can still mislead.

- **Whether a test is strong.** A function that names MON-009 and checks nothing passes the
  trace. Printed lines close this for anything with a number. For the rest it is closed by a
  reviewer reading the test beside the requirement's THEN.
- **Coverage.** Nothing here measures which lines or branches the tests reach. A project that
  must show coverage adds its tool as a gate, with its threshold in the repository.
- **The target.** Everything runs on the build machine. The arithmetic is integer and prints
  the same on any target, and that claim is itself untested until a target leg runs it. The
  threads and the scan need the real processor and the linked image.
- **How long a result is kept.** The table is on the run's page, which the hosting service
  keeps for a limited time. A release needs its table stored with the release; chapter 8 covers
  baselines.
- **Selection.** Every measure runs on every change. That is a selection only because the
  example is small. A project whose full run takes hours must write down what runs when.

## What an assessor looks for

Three processes of Automotive SPICE 4.0 cover verification of software, and they share a
pattern: specify the measures, select them, perform them and record the results, keep
traceability, and summarize and communicate.

| Process | The measure in the example | Where the evidence is |
|---|---|---|
| SWE.4 Software Unit Verification | The programs that print each unit's numbers | The markers that name units; the design's output blocks as the criteria; the result table |
| SWE.5 Software Component Verification and Integration Verification | For each part, the tests of its units; for the whole, the three-thread run of the joined monitor, under the sanitizer | `check_trace.py --tables`, the table of parts; `threads_stress.cpp`, its markers, both CI steps |
| SWE.6 Software Verification | Every requirement's row | The trace table with results, and the scan for MON-010 |

Four remarks keep this honest.

Each process asks that a measure be specified with its pass and fail criteria, its *entry and
exit criteria*, and the infrastructure it needs. The pass criteria are the requirement's THEN
and the design's lines. The infrastructure is the workflow file. Entry and exit criteria are
written nowhere in the example: in effect a measure is entered on every pull request and
exited when the job is green. An assessor will want that sentence written down, and chapter 8
puts it in the plan.

Each asks for a documented *selection*, with criteria for regression. "All of them, on every
change" is the example's, as the list above says.

SWE.5 is two things. It asks that each component be verified against its behaviour and
interfaces in the architecture (BP2, BP5), and separately that the components be integrated
and the result verified. For the first, `check_trace.py --tables` prints each part of the
model with its units and the tests that name them: the queue and the mailbox each run alone
between two threads, the high-pass and the meter through the program that prints their
numbers. The link is derived, since a test names units and a unit belongs to one part. The
standard says component measures are "related to software components but not to the software
units", so expect an assessor to ask which of those tests holds a part to the model's ports
and not to a unit's arithmetic. For the queue and the mailbox the answer is plain; for the
meter it is the same program as its unit verification. For the second, SWE.5 asks for a
defined sequence of integration. The example integrates once, five headers into one monitor,
and has nothing to say about order.

Each ends by asking that results be summarized and communicated. The table on the run's page
is the summary. Who must be told, and when, is a question about people that the next chapters
take up.

The next chapter is about reviews, decisions and change.
