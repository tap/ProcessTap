<!-- Copyright 2026 Timothy Place -->

# The monitor's decisions

Each entry is a choice the maintainer made about the example, in the shape
`tools/check_decisions.py` holds. An entry reaches `main` by a pull request the maintainer
merges, and that merge is the record of who decided.

## D-001 MON-004 at frequencies locked to the clock
- Date: 2026-12-17
- Question: The level design's model found that a sine at exactly a third or a quarter of the
  rate can read low by its phase, where MON-004 promised 0.3 dB. The first sweep, of three
  phases, said about 1 dB; a sweep of 16 found 2.81 dB at 12 kHz and the same effect at 6 and
  8 kHz, and the maintainer was told before the Limit was written.
- Options: a filter ahead of the detector that doubles the rate, about a third unit of code;
  or keep the detector and state a Limit.
- Recommended: a Limit, since programme is never locked to the converter's clock.
- Decision: a Limit, kept when the larger figures were known.
- Changed: MON-014 added; MON-004 names it; `satisfy 'MON-014' by meter` in the model.

## D-002 MON-013's figures
- Date: 2026-12-17
- Question: MON-013 said "within 1 dB" below 40 dB under full scale and called the figure
  provisional. The model measures 0.05 dB at worst to 60 dB down and 0.85 dB to 80.
- Options: leave 1 dB; or state what the model measures.
- Recommended: state what is measured, in two ranges.
- Decision: restate MON-013 with the measured figures.
- Changed: MON-013's THEN and rationale.

## D-003 The fourteen requirements
- Date: 2026-12-17
- Question: The requirements were Proposed while the designs, the code and the tests were
  written against them. All fourteen now have a part, a unit and a test that passes.
- Options: accept them as they stand; or first tighten MON-012, whose "more than 15 dB below
  its peak" is the standard's tolerance where the model reads 16.4 to 16.5 dB.
- Recommended: accept as they stand. MON-012 is a Limit, and the looser figure is the one a
  user can rely on.
- Decision: accepted as they stand.
- Changed: `STATUS: Accepted` on MON-001 to MON-014.
- Accepts: MON-001 4ee17578, MON-002 f9386ecf, MON-003 dc38210e, MON-004 1a51215a, MON-005
  28e75ec0, MON-006 fed17170, MON-007 059e1df0, MON-008 03399dee, MON-009 67c8391a, MON-010
  4c979f5b, MON-011 45e69927, MON-012 eab282d1, MON-013 cf765033, MON-014 7ff0639d
