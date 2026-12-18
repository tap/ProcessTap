<!-- Copyright 2026 Timothy Place -->

# ProcessTap

**When agents write most of the text, the scarce resource is the attention of the person who
decides. So every work product is sized and shaped for a human to review, and CI holds it
against its neighbours so the human does not have to.**

ProcessTap is a short book, a set of tools and one worked example. Together they show how to
write requirements, an architecture and a detailed design that people read and that an
Automotive SPICE assessor accepts at capability level 2, kept as text in one repository.

The book's ten chapters and three appendices, the tools and the example are written.

| Part | Where | What it holds |
|---|---|---|
| The book | `book/` | Ten chapters and three appendices in MyST, held to their own budgets |
| The tools | `tools/` | The trace, the model check, the design notebooks, the budgets, the CI workflows, for any C or C++ repository |
| The example | `example/` | A signal level monitor, built in the book's order |
| The starter | `starter/` | The smallest repository the checks pass on, which appendix C starts from and CI runs the quick start on |

`docs/statement.md` is the plan on one page: the reader, the scope, the chapters, and what is
settled and what is open.

No licence is chosen yet.
