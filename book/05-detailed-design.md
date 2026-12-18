<!-- Copyright 2026 Timothy Place -->

# Detailed design

The detailed design is where the method spends most of your attention, and where it was
learned. Look at three things in a design: its units, the one choice it argues for, and its
limits. Leave to the checks that its numbers are true, that its units agree with the
architecture, and that the code computes what the page says.

## What went wrong, and the shape that answers it

Look at the order of the six sections below. The order is the lesson of chapter 1's
41,764-word design, whose units were 7 % of the text and came last.

A detailed design describes *units*: the smallest pieces of the software that are designed and
verified on their own. Everything an assessor, a reviewer or a test needs from the design
hangs on the units, so they come second, straight after one paragraph of context. Every design
in this method has the same six sections in the same order, and a check refuses any other:

1. **Where it sits.** One paragraph: which parts of the architecture this design covers.
2. **The units.** Each with its part, its file, the requirements it answers, its interface,
   its ranges and what it keeps between calls.
3. **The design and why.** The choice made, the choice refused, and the reason.
4. **What the model measures.** Each requirement's figures, printed.
5. **Its limits.** Where the design stops working, stated by the design itself.
6. **What is open.** Questions for you, each with a recommendation.

% holds 1,375: python3 tools/check_budgets.py :: level\.md: (\d+) of
% holds 1,346: python3 tools/check_budgets.py :: threads\.md: (\d+) of
You can stop after section 2 and know what will be built. You can stop after section 3 and
know why. Sections 5 and 6 are where your decisions are. The example has two designs in this
shape: `example/design/level.md` on the arithmetic, 1,375 words, and
`example/design/threads.md` on what passes between threads, 1,346. The budget is 2,000
(`python3 tools/check_budgets.py`).

## A unit

:::{figure} figures/units.svg
:alt: Two designs, each with three units; each unit names its part, its requirements, its cells and its tests.

The six units of the two designs. A unit is the smallest thing the code and the tests name.
:::

Look at one unit whole. An assessor will ask for exactly these lines, and so will the agent
that writes the code.

```text
<a id="MON-U01"></a>
### The high-pass (MON-U01)
- Part: `HighPass`
- Where: `example/include/monitor/high_pass.h`
- Answers: MON-004, MON-005, MON-013
- Interface: one 16-bit sample in, one 32-bit value out, per frame: the sample times 4096
  with its mean removed.
- Ranges: any input. The output stays inside 2^30 in size, since a step between the two rails
  is the largest thing a sample can do.
- What it keeps: the last input and the last output.
- Its arithmetic: one 32 by 32 multiply to 64 bits, rounded to nearest.
```

The first three items tie the unit to its neighbours, and a check holds each. `Part` must be a
part of the model. `Where` must be a file that part owns. `Answers` is checked as a set: the
requirements that a part's units answer must be exactly those the model gives that part. Drop
MON-013 from this unit and the check says:

```text
level.md: the model's HighPass satisfies MON-013, which no unit of it answers
```

The remaining items are for a person. They are short on purpose. A unit that needs a page to
state its interface is two units.

The six units of the example are a high-pass filter, a detector and a scale in the first
design, and a queue, a mailbox and the monitor's three calls in the second. A unit here is
not a function or a file. The detector and the scale share a header and are designed
separately, because one is about time and the other about logarithms.

## A model that runs in the page

Look at the block marked `output`. Everything else in this section explains why you can
believe it without checking.

A design in prose can say anything. The long design in catenae quoted hundreds of figures, and
the reviewers could not tell which were measured and which were hoped for. So in this method a
design carries a small model of what it describes, written in the page as ordinary Python, and
every number the design relies on is printed by that model.

````text
```python
# @design(MON-U01)
HP_R = round(math.exp(-2 * math.pi * 4.0 / RATE) * 2**31)  # Q0.31
...
print("HP_R =", HP_R)
```

```output
HP_R = 2146359523
```
````

A fenced block marked `python` is a *cell*. Its first line names the unit it belongs to. The
block marked `output` under it holds what the cell printed. `tools/check_design.py` runs every
cell of a design, in order, and fails when a cell prints anything other than its output block.
Change one digit of an output by hand and the check says:

```text
level.md: cell 5 (line 226) does not print its output block:
    line 8, committed:   5000 Hz, 1.5 ms        -940  allowed  -1000 to   -800  holds
    line 8, printed:     5000 Hz, 1.5 ms        -941  allowed  -1000 to   -800  holds
```

There is no notebook format and no server behind this. The page is Markdown, readable in a
pull request as it stands, and the tool that runs it is one Python file. Running both designs
takes seconds, not minutes: 14 on the machine this was written on
(`time python3 tools/check_design.py`). An agent writing a design
runs the same tool with `--write` to fill the output blocks in.

% holds 173: python3 tools/check_design.py :: level\.md: its cells are (\d+) of
% holds 143: python3 tools/check_design.py :: threads\.md: its cells are (\d+) of
The cells are held to a budget too: 200 lines a design. The two designs have 173 and 143
(`python3 tools/check_design.py`). A
listing is something you review, and a model that outgrows a page has become a second
implementation.

### The model is the arithmetic, not a sketch of it

The model in `level.md` works in the same integers the code will: the same shifts, the same
rounding, the same constants. That is a choice with a cost, since a model in floating point is
quicker to write. What it buys is the strongest check in the method. A test program built from
the C++ prints the same lines as the design's cells, and a check fails when one line differs.
Chapter 2 showed that check catching a constant changed from 225 to 226 while every ordinary
test passed.

The check is one more test in the build file, and it is yours to add for each such program:

```text
add_test(NAME level_numbers_are_the_designs
    COMMAND python3 tools/check_design.py --printed-by level_numbers design/level.md)
```

Nothing fails if you leave it out. The program still runs and still passes its own verdict,
and its numbers are free to leave the design's. When you review a build file, look for one
such line per program that prints.

Not every design can do this. The design of the threads cannot print the same lines as real
threads, because real threads do something different on every run. Its model is of another
kind: it writes each thread as a list of steps and tries every order in which two threads'
steps can fall. Its lines read like this:

```text
queue: holds in each of 6535 states; at most 4 dropped
```

Its page says at the top what such a search cannot find, and the code is run beside real
threads under a sanitizer for that. A model has limits like anything else, and the design
states its model's.

## The choice, and the strawman

Look at section 3 of a design for one thing: the alternative that was refused, with its
numbers. If a design shows no alternative, nobody chose anything.

The meter's detector is the example. The textbook design is a single level that rises quickly
and falls slowly. The design's model tried it and printed where it fails:

```text
  5000 Hz, 1.5 ms       -1121  allowed  -1000 to   -800  FAILS
```

One level has one free number and the requirement's table has four rows. So the design uses
two levels and says why, in a paragraph, with the failing line above left in the page. You
are not asked to trust that the simpler design was considered. Its result is printed by a cell
that runs in CI.

The design of the threads does the same. Beside the queue that works it keeps a queue with two
lines in the wrong order, and the model prints `FAILS: a block was popped torn`. A reviewer
sees at once which line of the algorithm carries the weight.

## Limits and what is open

Look at these two sections of every design before anything else in it. They are short, and
they are addressed to you.

Section 5 is the design saying where it stops working. `threads.md` lists seven limits, among
them that two readers break the mailbox and nothing in the code can tell, and that the target
must have a lock-free 32-bit exchange. Each is a sentence. A limit that a user of the software
would meet becomes a requirement of kind Limit, as chapter 3 described; the rest stay here,
for whoever maintains the code.

Section 6 is the questions. `level.md` raised three. Two changed the requirements: MON-014 was
added and MON-013 restated, each decided by the maintainer in a sentence. The third offered to
tighten MON-012's wording and recommended leaving it, and it was left when the requirements
were accepted. This
is the form every question to the person who decides takes in this method: what was found, the
options, a recommendation.

## Before the code

Both designs were written and merged before a line of the C++ existed. Their history shows it
(`git log --oneline -- example/design example/include`).

Two things followed. The questions above reached the maintainer while changing the answer
cost a paragraph. And the code, when it came, was written against a page that already printed
every number it had to produce. The comparison found one disagreement, and it was the design
that was wrong: it gave the mailbox 28 bytes, and the compiled mailbox has 36. The page was
corrected and says 848 bytes in all. A check between neighbours does not know which of the
two is right. It makes them agree, and a person reads the difference.

## What no check holds

Look here as closely as at the designs.

- **The prose.** The check holds the output blocks. A sentence that says "the worst row sits
  at 44 % of its tolerance" is held by nothing, and when the first of these designs was
  written several such sentences disagreed with their cells until a reviewer compared them.
  Keep figures in the output blocks and let the prose point at them.
- **Whether the choice is the right one.** The check holds that the refused design fails as
  printed. It does not hold that no third design is better.
- **Whether the model is a fair model.** The search over threads treats memory as one list
  both threads see alike. The page says so. No check does.
- **The person's items of a unit.** `Interface`, `Ranges` and `What it keeps` are read, not
  checked.
- **Coding rules.** The example compiles with warnings as errors and without exceptions.
  That is not a coding standard, and a project that needs one adds its checker as a gate.

## What an assessor looks for

Automotive SPICE 4.0's Software Detailed Design and Unit Construction, SWE.3, has five base
practices.

| Practice | Where the evidence is |
|---|---|
| BP1 Specify the static aspects of the detailed design | Section 2 of each design: the units, their interfaces, ranges and what they keep |
| BP2 Specify dynamic aspects of the detailed design | Section 3, and for the threads the model of every interleaving |
| BP3 Develop software units | `example/include/monitor/`, held to the designs line for line |
| BP4 Ensure consistency and establish bidirectional traceability | `check_design.py`: units against the model's parts and requirements; the printed lines, code against design |
| BP5 Communicate agreed detailed design and developed units | The pull requests that carried them |

Two remarks. BP1 asks for valid ranges and physical units of inputs and outputs "from the
application domain perspective". The example's units state ranges and, where there is one, the
unit of measurement, such as hundredths of a dB; a reviewer should refuse a unit whose
`Ranges` line is empty. And BP3 asks that units are developed "according to coding
principles", which the last item of the list above says the example only begins to show.

The standard's own note says a unit's boundary is "driven by the semantics of the application
domain" and need not be one subroutine. That is how the units here were cut.

The next chapter is verification: what a test must name, and what it must print.
