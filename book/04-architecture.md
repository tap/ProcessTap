<!-- Copyright 2026 Timothy Place -->

# Architecture

The architecture is the second thing you decide: which parts the software has, what passes
between them, and which part may use which. Look at the parts and their dependencies, because
they are cheap to change now and dear to change later. Leave to a check that the tree of files
still agrees with what you approved.

## A model, and why it is text

Look at what the word *model* means here. It is narrower than what a modelling tool usually
sells.

Chapter 1 told of a model that went stale within weeks while its check reported 0 failures.
The lesson taken from it is that a model earns its keep only where a check compares it with
something else. So this model states structure and nothing more, and each kind of statement
in it is there because a check or a reader uses it:

- the parts, and the files each part owns;
- which part may depend on which;
- what passes between the parts, and from which thread;
- which part answers each requirement.

It states no number that a requirement states and nothing about how a part works. The first
belongs to the requirements and the second to the detailed design, and a fact written in two
places is a fact that will come to differ.

% holds 175: wc -l example/model/monitor.sysml :: ^\s*(\d+) 
The model is a text file, `example/model/monitor.sysml`, 175 lines, in the textual notation of
SysML v2. SysML is the systems modelling language many automotive projects already use, and
its second version has a standard textual form. Text in git gives the model what the code
already has: a diff you can read in a pull request, a history, and a check in CI. A pinned
open validator parses it, so the notation is held to the standard and not to this book's
reading of it.

## One part

Look at this part. The other four read the same way.

```text
part def BlockQueue {
    doc /* A ring between one thread that pushes and one that pops; its size is the
         * monitor's to choose. Neither waits: a push into a full ring drops the value and
         * counts it, and any thread may read the count. It knows nothing of audio. */
    @Owns { paths = "example/include/monitor/block_queue.h"; }
    port pushed : ~BlockPort;
    port popped : BlockPort;
    port dropped : CountPort;
}
```

`part def` names a part. The `doc` comment is the part's purpose in two or three sentences, and
it is the place for the one design decision an architecture must record: what the part does
not know. A queue that "knows nothing of audio" cannot grow a dependency on the meter without
somebody changing that sentence in front of you.

`@Owns` lists the files that are this part. It is this project's own annotation, and it is
what ties the model to the tree. The model file defines it at its top, and a model without
these lines does not resolve:

```text
package MonitorMetadata {
    private import ScalarValues::*;
    metadata def Owns { attribute paths : String[1..*]; }
    metadata def Planned;
}
```

The package of parts then imports it, and the requirements, by name:
`private import MonitorMetadata::*;` and `private import MonitorRequirements::*;`.
`starter/model/gauge.sysml` is the smallest whole model, 35 lines (`wc -l`).

A `port` is a place where something passes in or out. `BlockPort` carries blocks out; the
tilde reverses it, so `pushed` takes blocks in.

## The whole, and the threads

Look at the last lines of this excerpt before the first ones. An architecture has a static
side, what the parts are, and a dynamic side, who calls what and from where. For software
with an interrupt the second is where the risk lies.

```text
part def LevelMonitor {
    part queue : BlockQueue;
    part highPass : HighPass;
    part meter : Meter;
    part mailbox : Mailbox;

    part interrupt : Thread;
    part measuring : Thread;
    part reader : Thread;

    connect highPass.output to meter.input;

    message handOver of Block from interrupt to queue;
    message pop of Block from queue to measuring;
    message sample of Sample from measuring to highPass;
    message level of Level from meter to measuring;
    message count of Count from queue to measuring;
    message post of Reading from measuring to mailbox;
    message take of Reading from mailbox to reader;

    satisfy 'MON-009' by queue;
    satisfy 'MON-011' by queue;
}

dependency from LevelMonitor to BlockQueue;
```

The excerpt leaves out the comments and seventeen more `satisfy` lines. Read the seven
`message` lines as a table, each running the way its payload moves: the queue is touched by two
threads and the mailbox by two, and the filter and the meter by one only. That is the whole concurrency design at this level. It tells you
that two parts need a design about threads and two do not, before either is written.

`satisfy` says which part answers a requirement. `dependency` says which part may use which.
There are four, all from the monitor to the parts it joins; no part depends on a sibling.

## Planned parts first

Look at the order in which the model was written. This is rule 4 of chapter 1 for the
architecture: the question is cheapest before the code exists.

The model was committed before any header. Each of its five parts carried a mark, `@Planned`,
which means none of its files is written yet. The check treats a planned part differently: its
files need not exist, and its dependencies need not yet be used.

The mark cannot outstay its truth. When the first file of a planned part appears, the check
fails until the mark is removed, and from then on the part is held in full. The history shows
it: the model's first commit has five marks, two went with the commit that wrote the filter
and the meter, and three with the commit that wrote the queue, the mailbox and the monitor
(`git log -p --follow example/model/monitor.sysml`). Today the check reports none:

```text
check_model: 6 parts (0 planned), 6 paths owned, 4 dependencies, 14 requirements
check_model: 0 failures
```

The sixth part is `Thread`, which owns no file.
:::{figure} figures/parts.svg
:alt: LevelMonitor containing BlockQueue, HighPass, Meter and Mailbox, each with its files and requirements.

The static side, drawn from the model: the parts, the files each owns, the requirements each answers, and what may use what.
:::

:::{figure} figures/threads.svg
:alt: A sequence across three threads and four parts: seven messages in the model's order.

The dynamic side, drawn from the model's messages. Read it top to bottom. The two places a value crosses from one dark column to another, through the queue and through the mailbox, are where the design of the threads does its work.
:::


% holds 175: wc -l example/model/monitor.sysml :: ^\s*(\d+) 
What you reviewed, then, was 175 lines with no code behind them, and the questions were the
ones that matter at that moment. Should the meter define the reading, or the mailbox? Should
the queue know what a block is? Each has an answer in the model, and changing one cost a line.

## What the check holds

Leave these to CI. Each is shown with the defect it refuses, because that is what tells you
what a green result means.

**Every file has one owner.** Add a header that no part owns, and `git add` it, since the
check reads the files git tracks:

```text
check_model: example/include/monitor/peak_hold.h: no part owns it
```

This is the check catenae lacked when 136 of its 184 files were owned by no part and its
diagrams presented a quarter of the library as the whole. A new file forces a decision: it
joins a part, or it is a new part, and either way the model changes in the same pull request.

**An include needs a dependency.** Make the meter include the mailbox's header:

```text
check_model: example/include/monitor/meter.h includes example/include/monitor/mailbox.h:
  no dependency from Meter to Mailbox
```

The code may only do what the model allows. An agent that reaches across parts because it is
convenient is stopped here, and the question comes to you as one line of model to approve or
refuse.

**A dependency must be used.** Add `dependency from Meter to HighPass` with no include behind
it:

```text
check_model: dependency from Meter to HighPass: no file of Meter includes one of HighPass
```

This is the other direction. A model that permits more than the code does has gone stale just
as surely, and it is the direction nobody notices.

**Every requirement has a part.** Remove the line that gives MON-009 to the queue:

```text
check_model: MON-009: no part satisfies it
```

The list of requirements the model sees is itself generated from the requirements file, by
`tools/check_model.py --write-requirements`, into the package the model imports. The check
fails when the two differ, so a new requirement cannot be forgotten here.

Two more complete the set. The validator must accept the model with no diagnostic, and every
part that owns a file must be used somewhere under the top part, so that a part cannot sit in
the model unconnected. Each of these six has a seeded test of its own among the checks' tests
(`python3 -m unittest discover -s tools/tests`).

## What no check holds

Look here closely. This list is longer than the last chapter's, and one item on it is the very
thing that went wrong in catenae.

- **Ports, connections and messages.** The check does not compare them with the code. Nothing
  fails if the code hands the queue's blocks straight to the meter, or if a fourth thread
  calls the mailbox. In catenae it was a part's parameters and ports that went stale. Here the
  detailed design narrows the gap: the design of the threads declares its units against these
  parts, and its tests run the three calls from three real threads under a sanitizer that
  reports any access the design did not allow. The lines themselves are still held by review
  alone.
- **Whether these are the right parts.** No check prefers four parts to three.
- **Whether the `doc` sentences are true.** "It knows nothing of audio" is held only as far as
  the dependencies hold it.
- **Includes that are not written with quotes.** The check reads `#include "..."`. A part that
  reaches another through a build setting or a forward declaration is not seen.
- **A picture.** There is no drawn view of the model yet. Reviewers who think in diagrams
  will want one, and a view must be generated from the model and never drawn beside it, or it
  is a second thing to keep in step.

## Size

% holds 805: python3 tools/check_budgets.py :: monitor\.sysml: (\d+) of
The model is held to 900 words and stands at 805
(`python3 tools/check_budgets.py`). The budget is for a file: a larger product has a model
file for each component and one above them that joins the components, each read whole in a
sitting. A model that needs more words than that is describing how its parts work.

## What an assessor looks for

Look at this if you will be assessed. Automotive SPICE 4.0's Software Architectural Design,
SWE.2, has five base practices.

| Practice | Where the evidence is |
|---|---|
| BP1 Specify static aspects | The parts, their ports and what each carries, the connections and the dependencies |
| BP2 Specify dynamic aspects | The three threads and the seven messages; the behaviour across threads is in the design of the threads |
| BP3 Analyze software architecture | The `doc` sentences that say what a part does not know; the designs' models, for timing and memory |
| BP4 Ensure consistency and establish bidirectional traceability | The `satisfy` lines, held in both directions by `check_model.py`; ownership and includes, for consistency with the code |
| BP5 Communicate agreed software architecture | The pull request that carried the model |

Three remarks keep this honest.

BP2 asks for the behaviour of the components "in different software modes". The monitor has
one mode. A product with start-up, degraded and shut-down modes needs them stated, and this
model has no example of how.

BP3 asks for a documented rationale for the architectural decisions, and for analysis of
aspects such as timing and resource consumption. The example's rationale is a sentence a
part. That is enough for five parts and would not be for fifty. The measured figures, 848
bytes and the count of blocks lost against how long the measuring thread is held, are in the
design of the threads, one work product further on.

BP4's own note says that links alone do not show consistency. That is why the check compares
the model with the files and the includes as well as counting `satisfy` lines.

The next chapter is the detailed design, where most of the method's weight rests.
