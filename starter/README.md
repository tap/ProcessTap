<!-- Copyright 2026 Timothy Place -->

# A starter

The smallest repository the method's checks pass on: one stakeholder need, two requirements, a model of two parts,
one design with one unit, a header, a test, and one decision. Appendix C of the book starts
from it. Copy it and `tools/` into an empty repository, change the block marked "Yours to
change" at the head of each tool, and replace the gauge with your first component.

`tools/tests/quick_start.py` does exactly that on every pull request to this repository, runs
each step's check, and then seeds three defects and expects each check to fail. Its `CHANGES`
table is every edit the starter's layout needs.

The workflow here runs the checks of steps 1 to 6. Add `check_plan.py` and
`check_baseline.py` to it at step 8, when you have a plan and a baseline for them to hold.
