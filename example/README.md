<!-- Copyright 2026 Timothy Place -->

# The example: a signal level monitor

It is built in the book's order, so what is here is what has been written so far.

| Work product | Where | State |
|---|---|---|
| Requirements | `requirements/monitor.sdoc`, in the grammar `requirements/monitor.sgra` | 13, each Proposed until the maintainer accepts it |
| Architecture model | `model/monitor.sysml`; `model/requirements.sysml` is generated | five parts, each planned: no file of theirs is written |
| Detailed design | `design/level.md`, the arithmetic: three units over a model that runs in the page | written before the code; three questions open in its last section. The threads' design is not yet written |
| Code and tests | | not yet written; C++17 |

The meter's figures are those of EBU Tech 3205-E (second edition, 1979), normal mode. A
requirement's rationale names the clause, or says that the figure is this project's own.
