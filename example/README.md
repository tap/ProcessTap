<!-- Copyright 2026 Timothy Place -->

# The example: a signal level monitor

It is built in the book's order, so what is here is what has been written so far.

| Work product | Where | State |
|---|---|---|
| Requirements | `requirements/monitor.sdoc`, in the grammar `requirements/monitor.sgra` | 14, accepted by the decision D-003 |
| Decisions | `decisions.md` | five, each with its question, options, recommendation and choice; the third accepts the fourteen requirements, and the last two restate two limits after a review |
| Reviews | `reviews/2026-12-17.md` | one adversarial review: seventeen findings that survived their verifiers, two of them choices for the maintainer |
| Plan | `plan.md` | one page: objectives, who does what, the measures with their criteria, and each work package's budget, estimate and actual |
| Baselines | `baselines/0.1.md` | one: the commit, each configuration item's hash there, the decisions in force and the results of the tests |
| Architecture model | `model/monitor.sysml`; `model/requirements.sysml` is generated | five parts, each with its files written |
| Detailed design | `design/level.md`, the arithmetic, and `design/threads.md`, the threads: six units, each over a model that runs in its page | written before the code, which is held to them |
| Code and tests | `include/monitor/`, `tests/`, built by `CMakeLists.txt` | C++17, all five parts written. `tests/level_numbers.cpp` and `tests/threads_numbers.cpp` print their designs' numbers from the code; `tests/threads_stress.cpp` runs it beside real threads, in CI under the thread sanitizer too; `tests/monitor_calls.cpp` runs its calls on one thread, where each count is exact; `tests/monitor_image.cpp` is the monitor alone, compiled and scanned for an allocator |

The meter's figures are those of EBU Tech 3205-E (second edition, 1979), normal mode. A
requirement's rationale names the clause, or says that the figure is this project's own.
