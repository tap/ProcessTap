<!-- Copyright 2026 Timothy Place -->

# What the monitor is for

The monitor has no system above it. Its requirements come from what its stakeholder needs of
it, and the stakeholder is the maintainer, as the person who will put it in a product. Each
need below is answered by requirements of `requirements/monitor.sdoc`, and
`tools/check_trace.py` holds the links both ways: a need no requirement answers fails, and so
does a requirement that answers no need.

A need is not a requirement. It says what is wanted and has no number; the requirements that
answer it have the numbers.

## STK-001 The level reads as a programme meter's does

An engineer who knows a peak programme meter can read this one without being told how it
differs: the same scale, the same response to a burst, the same return, at any frequency of
programme and whatever the signal's offset or polarity, and a floor when there is nothing.

- Answered by: MON-001, MON-002, MON-003, MON-004, MON-005, MON-006, MON-007

## STK-002 Measuring never holds up the audio

The interrupt that delivers audio is not made to wait by the meter, and the meter fits a
small target with memory fixed when it is built.

- Answered by: MON-009, MON-010

## STK-003 The reading reaches whoever displays it

Another thread can take the newest reading at any moment, often enough to follow by eye.

- Answered by: MON-008

## STK-004 Where the reading departs from the signal, it says so

Every case in which the reading is not the signal's true level is stated with its size, and
audio that was lost is counted and reported, not hidden.

- Answered by: MON-011, MON-012, MON-013, MON-014
