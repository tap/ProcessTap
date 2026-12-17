<!-- Copyright 2026 Timothy Place -->

# The example: a signal level monitor

It is built in the book's order, so what is here is what has been written so far.

| Work product | Where | State |
|---|---|---|
| Requirements | `requirements/monitor.sdoc`, in the grammar `requirements/monitor.sgra` | 14, each Proposed until the maintainer accepts it |
| Architecture model | `model/monitor.sysml`; `model/requirements.sysml` is generated | five parts, three of them still planned: no file of theirs is written |
| Detailed design | `design/level.md`, the arithmetic, and `design/threads.md`, the threads: six units, each over a model that runs in its page | written before the code, which is held to them |
| Code and tests | `include/monitor/`, `tests/`, built by `CMakeLists.txt` | C++17. The high-pass and the meter are written, and `tests/level_numbers.cpp` prints the design's numbers from them; the queue, the mailbox and the monitor are not yet written |

The meter's figures are those of EBU Tech 3205-E (second edition, 1979), normal mode. A
requirement's rationale names the clause, or says that the figure is this project's own.
