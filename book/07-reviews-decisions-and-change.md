<!-- Copyright 2026 Timothy Place -->

# Reviews, decisions and change

Every check in the last four chapters compares one work product with its neighbour. None of
them asks whether the neighbours are right together, or whether the check itself can be
fooled. A review asks that, and a review by agents produces far more text than you can read.
So this chapter is about what reaches you. Look at one page of findings and at each choice it
asks of you. Leave to agents the reading, the arguing and the reproducing, and leave to CI
that what you chose is still what the repository says.

## Agents review, and other agents try to refute them

Look at how the review was set up before you look at what it found.

The example was reviewed once, whole, on the day its fourteen requirements were accepted.
Four agents each read it with one question: do the tests hold the requirements, does the code
do what the designs say, is the model the code, and can a check pass when it should fail. One
question each keeps a reviewer from writing a general essay.

A reviewer's report is not what you read. Reviewers are rewarded, in effect, for finding
things, and a finding that sounds right costs you the same attention as one that is right. So
two more agents were given the major findings and one instruction: refute each, or reproduce
it yourself in a clone of your own. Of twenty claims they confirmed seventeen and three in
part. The parts they cut away are the reason to have them:

- A reviewer wrote that no test calls `reset()`. One file does; it is compiled and never run.
  The finding stood, and its evidence changed.
- A reviewer wrote that one change of a cell's fence hides a design's number. It does for
  four of the ten cells. For the others a later cell fails.
- A reviewer wrote that an object built for link-time optimisation hides every allocator call
  from the scan. With the compiler the example uses, it hides `malloc` and its kin, and
  `operator new` is still caught.

## One page

Look at `example/reviews/2026-12-17.md`. It is 800 words at most, by a budget, and it is the
only thing the review asks you to read.

The page states what a verifier reproduced, never what a reviewer said. It groups the
findings by what they ask of you, and that grouping is the design of the page. Two findings
contradicted requirements you had accepted hours earlier, so they come first, each with its
options and a recommendation:

```text
| R2 | MON-012: a full-scale rectangular pulse of 17 to 23 frames reads less than
       15 dB below 0 dB (-13.05 at 23). Sine bursts of those lengths hold. The one
       test is one sine burst. | Restate MON-012 for a sine burst, the rectangular
       figure given as measured; or shorten the meter's rise. | Restate, and test
       both shapes. |
```

The other fifteen need no choice from you beyond "fix them": four changes to the code that
every test let pass, four places where the model was not the code, and seven ways a check
could pass when it should fail. Each group has one recommendation. The maintainer's whole
reply to the page was a sentence.

Three of the findings are worth a second look, because each is a hole in an earlier chapter.

**A test can be named and weak.** Chapter 6 said that nothing checks whether a test is
strong. The review measured it. An agent emptied every `reset()` in the code and all seven
tests passed. It made the count of dropped blocks always zero and the test of the threads
passed 24 runs of 60. The fix is a test on one thread, where each count is exact, and the
changed code kept as the proof:

```text
blocks lost: the reading carries the count, 5: FAILS
```

**A model nobody runs drifts.** Chapter 4 said that ports and messages are held by review
alone. This is that review, and it found the model wrong in four places soon after it was
written. The meter was drawn emitting the reading. In the code the monitor builds it,
from the meter's level and a count that another thread writes. The count crossed between
threads and the model did not show it.

**A check is code, and fails open.** The step that puts the trace on each run's page piped
its output through another program, and so reported that program's success. Eight failures
went through it and the job stayed green. The author of that step and the author of this
chapter are the same agent. This is why the reviewers are others.

## A decision is a record of five lines

Look at an entry of `example/decisions.md` as the place where your sentence becomes something
a tool can hold.

```text
## D-005 MON-012 by the transient's shape
- Date: 2026-12-17
- Question: MON-012 said any transient under 0.5 ms reads more than 15 dB below its
  peak. A full-scale pulse held for 0.48 ms reads 12.9 dB below a full-scale sine;
  bursts of a sine hold the 15 dB (review of 2026-12-17, R2).
- Options: restate MON-012 by shape, with the pulse's figure; or shorten the meter's
  rise, which MON-002's table fixes.
- Recommended: restate, and test both shapes.
- Decision: restate. Any shape reads more than 12.5 dB below a sine of the same peak,
  and a burst of a sine of 1 kHz or more than 15 dB below.
- Changed: MON-012's WHEN and THEN; `level.md`'s rows for three shapes and three
  sines, and the same rows from `level_numbers.cpp`.
- Accepts: MON-012 7a7161b2
```

The question names the finding it came from. The options and the recommendation are what you
were shown. The decision is what you said. `Changed` lists the work products it touched. An
entry reaches the main branch only in a pull request you merge, and that merge is the record
of who decided and when.

The last line is the one a tool reads. `7a7161b2` is a fingerprint of MON-012's kind, its
WHEN and its THEN as you accepted them. `tools/check_decisions.py` computes it again on every
change. Change a figure in an accepted requirement without a new entry, and it says:

```text
check_decisions: MON-014 is Accepted, and its WHEN, THEN or KIND is not what D-004 accepted
```

So an agent cannot move an accepted number quietly, in a rewrite of some other paragraph. It
can still propose to: it writes the new text, a new entry with the new fingerprint, and the
question. You see all three in one pull request. The rationale is outside the fingerprint, so
explaining a requirement better does not need your signature.

## A change runs back through the chain

:::{figure} figures/decisions.svg
:alt: Five decisions across, fourteen requirements down; a fingerprint where a decision accepted a requirement's text.

Every decision so far against the requirements it touched. MON-004, MON-012 and MON-014 were each accepted twice: the second fingerprint is the text that stands.
:::

Look at the order of the commits in the change that answered R1.

MON-014 said a sine at *exactly* 12 kHz can read low. The review found that a sine a quarter
of a hertz away reads nearly as low, once a second. The repair was not an edit to the sentence.
It ran the method again from the top, in one pull request:

1. The design's model swept each frequency from both sides and printed where the reading
   comes back inside MON-004. That gave the widths.
2. The requirement was restated with those widths, and the decision entry written.
3. The code's test printed the same rows, and the check held each to the design.

The design came before the words for the same reason as in chapter 3: a number in a
requirement should be one that something measured. And the order paid at once. The page had
recommended "13 dB" for the other finding. The sweep tried every place a pulse can land in a
period and found 12.97, so the requirement says 12.5. A figure taken from the review would
have been wrong on the day it was accepted.

## What no check holds

- **That a review happened.** Nothing fails if a release is made with no review at all. The
  page is in the repository, dated; whether one is due is a line for the plan in chapter 8.
- **That the reviewers were good.** Four questions found seventeen things. A fifth question
  would have found more. The verifiers bound how much of what you read is false, and nothing
  bounds what was never looked for.
- **That a finding is closed.** The page ends with a table of what closed each finding,
  written by hand. No tool reads it.
- **That a decision was yours.** The record of who decided is the merge. On a repository
  where an agent can merge, or where the main branch takes a push, that record means nothing.
  Protect the branch.
- **The minutes.** This book's measure is the attention each work product costs, and the
  example's log has the words, 644 on this page when it was read, and not the minutes.

## What an assessor looks for

Automotive SPICE 4.0 rates reviews, problems and changes in three supporting processes, and
asks at capability level 2 that every work product be reviewed (GP 2.2.4).

| Process | What it asks | In the example |
|---|---|---|
| SUP.1 Quality Assurance | Independent assurance of work products against criteria, results documented, non-conformances resolved | The review page; the criteria are the four questions; the resolutions are the table at its end |
| SUP.9 Problem Resolution Management | Each problem identified, analysed for cause and impact, tracked to closure | R1 to R17, each with what reproduced it; closure by pull request |
| SUP.10 Change Request Management | Each change request recorded, analysed, approved before implementation, traced to the work products it affects, confirmed | D-001 to D-005: question, options, `Changed`, and the merge |

Four remarks keep this honest.

SUP.1 asks for independence, and its note says what that means: no self-monitoring. An agent
reviewing an agent's work is not independent in any sense an assessor will accept, however
many there are. The independent party here is the person who decides, and what the agents do
is make that person's review possible in one page. Say so plainly, and expect the question.

SUP.9 asks that a status be assigned to each problem. A finding here has none until the table
at the end of the page says what closed it. A project with more than one review open at a
time needs a status a tool can read, and an issue tracker is the ordinary answer.

SUP.10 asks that a change be approved *before* implementation. Here the maintainer chose in a
sentence, the agent implemented, and the merge approved the result. For a restated limit that
is enough. For a change that costs a week, the approval must come before the week, and the
decision entry should be merged alone first.

SUP.1 and SUP.9 both ask for regular reporting of trends. One review is not a trend.

The next chapter is about plans and baselines.
