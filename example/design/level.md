<!-- Copyright 2026 Timothy Place -->
# The level: from samples to a reading

This is the detailed design of the monitor's arithmetic: what happens to a sample between the
queue and the mailbox. It was written before the code, over a model that runs in this page.
Every number below is printed by a cell of that model, and `tools/check_design.py` runs the
cells again and fails when a number here is not what they print. The model works in the
integers the code will, so the code is later held to it bit for bit.

What the model found went to the maintainer and is recorded under *What is open*: one
requirement could not be met as it was worded, which became the Limit MON-014, and one was
waiting for its figures, which MON-013 now states.

## 1. Where it sits

The architecture model (`example/model/monitor.sysml`) gives this design two parts of four:
`HighPass` takes one sample at a time, and `Meter` turns its output into one level each period
of 480 frames, which it counts. Both run on the measuring thread and neither knows of the queue
or the mailbox. Unpacking a block into samples and building a `Reading` from the level are
`LevelMonitor`'s, and how a block and a reading cross threads is the other design's.

## 2. The units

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

<a id="MON-U02"></a>
### The detector (MON-U02)
- Part: `Meter`
- Where: `example/include/monitor/meter.h`
- Answers: MON-002, MON-003, MON-005, MON-006, MON-012, MON-014
- Interface: one high-pass value in per frame; its level is read at the end of a period.
- Ranges: any input of U01. Its two levels are 64-bit and never negative.
- What it keeps: two levels, a fast one and a slow one.
- Its arithmetic: per frame and level, a compare, and one 64-bit multiply and shift.

<a id="MON-U03"></a>
### The scale (MON-U03)
- Part: `Meter`
- Where: `example/include/monitor/meter.h`, `example/include/monitor/reading.h`
- Answers: MON-001, MON-007, MON-008, MON-013
- Interface: once a period, the detector's level in and a reading out, in hundredths of a dB.
- Ranges: a level of 0 and any reading below -9,000 give -9,000.
- What it keeps: the count of frames in the period.
- Its arithmetic: a base-2 logarithm by 14 squarings, once in 480 frames. No table, no
  division, no floating point.

## 3. The design and why

**The high-pass** is the one-pole filter `h = R (h + x - x')`, with its corner at 4 Hz. The
corner is bounded from both sides: MON-004 wants 31.5 Hz within 0.3 dB, which a corner above
8.4 Hz loses, and MON-005 wants an offset gone in 12 s, of which the meter's own return from
half scale to the floor takes 9.8. Its state carries 12 more bits than a sample. Rounded to
nearest, it can stop up to 0.23 of a sample's step from zero, which is 12 dB under the floor; had
it been truncated it would stop twice as far, and always on one side.

```python
# @design(MON-U01)
import math

RATE, PERIOD, FLOOR = 48000, 480, -9000
HP_R = round(math.exp(-2 * math.pi * 4.0 / RATE) * 2**31)  # Q0.31


def high_pass(samples):
    h, last, out = 0, 0, []
    for x in samples:
        h = (HP_R * (h + ((x - last) << 12)) + (1 << 30)) >> 31
        last = x
        out.append(h)
    return out


print("HP_R =", HP_R)
print("rests within", math.ceil(0.5 / (1 - HP_R / 2**31)), "of 4096 a step")
```

```output
HP_R = 2146359523
rests within 956 of 4096 a step
```

**The detector** is where the first draft failed. One level that rises by a share of what it
lacks and falls at a constant rate in dB is the textbook meter (Zölzer, *Digital Audio Signal
Processing*, ch. 7), and it can be set to read a 10 ms burst 2 dB low as the standard defines
the integration time. Set so, it reads the two shortest bursts lower than MON-002 allows: the
last lines of the MON-002 cell below show it. A single level has one free number and the table
has five rows. So there are two levels, a fast one that takes 1/32 of what it lacks and a slow
one that takes 225/32768, and the reading is of their sum with the slow one weighted four
times. The three numbers were fitted by the model to the table, and the worst row sits at 44 %
of its tolerance. Both levels fall by the same factor, so the return stays one constant rate.

The levels carry 28 bits below a sample's step. With fewer, the fall stops being a constant
rate once the level times the release rounds to nothing; with 28 that happens 165 dB down.

```python
# @design(MON-U02)
FAST, SLOW = 1024, 225  # Q0.15: the share of (|h| - level) a frame adds
RELEASE = round((1 - 10 ** (-24 / 20 / (2.8 * RATE))) * 2**29)  # Q0.29, 24 dB in 2.8 s


def detect(values, rise_fast=FAST, rise_slow=SLOW):
    fast = slow = 0
    out = []
    for i, h in enumerate(values):
        m = abs(h) << 16
        fast += (rise_fast * (m - fast)) >> 15 if m > fast else -((fast * RELEASE) >> 29)
        slow += (rise_slow * (m - slow)) >> 15 if m > slow else -((slow * RELEASE) >> 29)
        if (i + 1) % PERIOD == 0:
            out.append(fast + 4 * slow)
    return out


print("RELEASE =", RELEASE)
```

```output
RELEASE = 11037
```

**The scale** turns a level into hundredths of a dB once a period. The logarithm is the
shift-and-square one (Turner, "A Fast Binary Logarithm Algorithm", *IEEE Signal Processing
Magazine*, 2010): the position of the top bit, then 14 bits of fraction, one squaring each. A
step of its result is 0.0004 dB. `ZERO` is what a sine with its peaks at full scale reads, so
that it reads 0 dB (MON-001); it is a measured constant of this design, and the cell fails if
the model stops producing it.

```python
# @design(MON-U03)
def log2_q14(v):
    e = v.bit_length() - 1
    m = v << (31 - e) if e <= 31 else v >> (e - 31)  # [2^31, 2^32)
    f = 0
    for _ in range(14):
        m = (m * m) >> 31
        f <<= 1
        if m >> 32:
            f |= 1
            m >>= 1
    return (e << 14) | f


ZERO = 742000


def reading(level):
    if level <= 0:
        return FLOOR
    return max(FLOOR, ((log2_q14(level) - ZERO) * 9633 + (1 << 17)) >> 18)  # 602.06 / 2^14, Q18


def sine(hz, frames, peak=32767, phase=0.0):
    return [round(peak * math.sin(2 * math.pi * hz * i / RATE + phase)) for i in range(frames)]


def readings(samples, *rises):
    return [reading(level) for level in detect(high_pass(samples), *rises)]


full_scale = log2_q14(detect(high_pass(sine(1000, RATE)))[-1])
assert full_scale == ZERO, full_scale
print("ZERO =", full_scale)
```

```output
ZERO = 742000
```

## 4. What the model measures

Each cell drives the whole path with the signal a requirement names and prints the reading
beside what the requirement allows. A reading is in hundredths of a dB. The code is held
to these cells: `example/tests/level_numbers.cpp` prints the same lines from the C++, and the
build fails when one of them is not a line here. The first line is there for that alone: a
second of noise through both units, summed, which no two different arithmetics share.

```python
# @design(MON-U01, MON-U02, MON-U03)
def show(name, got, low, high):
    print(f"{name:<22}{got:>7}  allowed {low:>6} to {high:>6}  {'holds' if low <= got <= high else 'FAILS'}")


noise, x = [], 1
for _ in range(RATE):
    x = (x * 1103515245 + 12345) & 0x7FFFFFFF
    noise.append((x >> 15) - 32768)
print("noise for a second:", sum(high_pass(noise)), sum((i + 1) * r for i, r in enumerate(readings(noise))))

print("MON-001 and MON-013: a 1 kHz sine, its peaks L dB below full scale")
low = {L: readings(sine(1000, RATE // 2, 32767 * 10 ** (-L / 20)))[-1] for L in range(0, 96)}
for L in (0, 10, 20, 30, 40):
    show(f"  L = {L}", low[L], -100 * L - 30, -100 * L + 30)
print("the reading furthest from the level, at each whole dB of a range")
for first, last, tolerance in ((0, 40, 30), (40, 60, 10), (60, 80, 100)):
    L = max(range(first, last + 1), key=lambda L: abs(low[L] + 100 * L))
    show(f"  L = {first} to {last}", low[L] + 100 * L, -tolerance, tolerance)
print("readings that rise as the level falls, L = 0 to 95:", sum(low[L + 1] > low[L] for L in range(95)))
print("the first L that reads the floor:", min(L for L in low if low[L] == FLOOR))
```

```output
noise for a second: 1672631208 -190610
MON-001 and MON-013: a 1 kHz sine, its peaks L dB below full scale
  L = 0                     0  allowed    -30 to     30  holds
  L = 10                -1000  allowed  -1030 to   -970  holds
  L = 20                -2000  allowed  -2030 to  -1970  holds
  L = 30                -3000  allowed  -3030 to  -2970  holds
  L = 40                -4000  allowed  -4030 to  -3970  holds
the reading furthest from the level, at each whole dB of a range
  L = 0 to 40               1  allowed    -30 to     30  holds
  L = 40 to 60             -5  allowed    -10 to     10  holds
  L = 60 to 80             85  allowed   -100 to    100  holds
readings that rise as the level falls, L = 0 to 95: 0
the first L that reads the floor: 87
```

```python
# @design(MON-U02)
print("MON-002: the highest reading of a burst, below the same sine's steady reading")
TABLE = ((5000, 100, 0, 50), (5000, 10, 200, 50), (5000, 5, 400, 75), (5000, 1.5, 900, 100), (10000, 0.5, 1700, 200))


def burst(hz, ms, lead, *rises):
    steady = readings(sine(hz, RATE // 2), *rises)[-1]
    return max(readings([0] * lead + sine(hz, round(ms * RATE / 1000)) + [0] * 960, *rises)) - steady


for hz, ms, below, tolerance in TABLE:
    worst = [burst(hz, ms, lead) for lead in (0, 120, 240, 479)]
    for got in (min(worst), max(worst)):
        show(f"  {hz} Hz, {ms} ms", got, -below - tolerance, -below + tolerance)
print("MON-012: a burst of 10 kHz for 0.25 ms, below the same sine's steady reading")
show("  10000 Hz, 0.25 ms", burst(10000, 0.25, 0), FLOOR, -1500)
print("MON-012: 23 frames at full scale after silence, the highest reading wherever they land")
SHAPES = (("one polarity", [32767] * 23), ("alternating", [32767 if i % 2 else -32768 for i in range(23)]),
          ("two halves", [-32768] * 11 + [32767] * 12))
for name, shape in SHAPES:
    show(f"  {name}", max(max(readings([0] * lead + shape + [0] * 960)) for lead in range(480)), FLOOR, -1250)
for hz in (1000, 8000, 12000):
    tops = [max(readings([0] * lead + sine(hz, 23, 32767, 2 * math.pi * k / 16) + [0] * 960))
            for k in range(16) for lead in range(0, 480, 60)]
    show(f"  a sine of {hz} Hz", max(tops), FLOOR, -1500)
print("the same with one level, its rise the one that reads the 10 ms burst nearest 2 dB low")
one = min(range(200, 300), key=lambda rise: abs(burst(5000, 10, 0, rise, rise) + 200))
for hz, ms, below, tolerance in TABLE:
    show(f"  {hz} Hz, {ms} ms", burst(hz, ms, 0, one, one), -below - tolerance, -below + tolerance)

print("MON-003: the return from a 1 kHz sine, frames to fall each 6 dB")
fall = readings(sine(1000, RATE) + [0] * (3 * RATE))[99:]
marks = [next(i for i, r in enumerate(fall) if r <= fall[0] - 600 * k) * PERIOD for k in range(5)]
for k in range(1, 5):
    show(f"  {6 * k - 6} to {6 * k} dB", marks[k] - marks[k - 1], 28800, 38400)
show("  24 dB", marks[4], 120000, 148800)
```

```output
MON-002: the highest reading of a burst, below the same sine's steady reading
  5000 Hz, 100 ms          -1  allowed    -50 to     50  holds
  5000 Hz, 100 ms          -1  allowed    -50 to     50  holds
  5000 Hz, 10 ms         -184  allowed   -250 to   -150  holds
  5000 Hz, 10 ms         -178  allowed   -250 to   -150  holds
  5000 Hz, 5 ms          -382  allowed   -475 to   -325  holds
  5000 Hz, 5 ms          -377  allowed   -475 to   -325  holds
  5000 Hz, 1.5 ms        -941  allowed  -1000 to   -800  holds
  5000 Hz, 1.5 ms        -937  allowed  -1000 to   -800  holds
  10000 Hz, 0.5 ms      -1647  allowed  -1900 to  -1500  holds
  10000 Hz, 0.5 ms      -1643  allowed  -1900 to  -1500  holds
MON-012: a burst of 10 kHz for 0.25 ms, below the same sine's steady reading
  10000 Hz, 0.25 ms     -2167  allowed  -9000 to  -1500  holds
MON-012: 23 frames at full scale after silence, the highest reading wherever they land
  one polarity          -1297  allowed  -9000 to  -1250  holds
  alternating           -1292  allowed  -9000 to  -1250  holds
  two halves            -1291  allowed  -9000 to  -1250  holds
  a sine of 1000 Hz     -1644  allowed  -9000 to  -1500  holds
  a sine of 8000 Hz     -1637  allowed  -9000 to  -1500  holds
  a sine of 12000 Hz    -1593  allowed  -9000 to  -1500  holds
the same with one level, its rise the one that reads the 10 ms burst nearest 2 dB low
  5000 Hz, 100 ms          -1  allowed    -50 to     50  holds
  5000 Hz, 10 ms         -200  allowed   -250 to   -150  holds
  5000 Hz, 5 ms          -441  allowed   -475 to   -325  holds
  5000 Hz, 1.5 ms       -1121  allowed  -1000 to   -800  FAILS
  10000 Hz, 0.5 ms      -1936  allowed  -1900 to  -1500  FAILS
MON-003: the return from a 1 kHz sine, frames to fall each 6 dB
  0 to 6 dB             33600  allowed  28800 to  38400  holds
  6 to 12 dB            33600  allowed  28800 to  38400  holds
  12 to 18 dB           33600  allowed  28800 to  38400  holds
  18 to 24 dB           33600  allowed  28800 to  38400  holds
  24 dB                134400  allowed 120000 to 148800  holds
```

```python
# @design(MON-U01, MON-U02)
print("MON-004 and MON-014: a sine at half scale; its lowest and highest reading over 16")
print("phases, against 1 kHz")
ref = readings(sine(1000, RATE, 16384))[-1]
for hz, low, high in ((5, None, None), (8, None, None), (12, -200, 200), (20, -200, 200), (31.5, -30, 30), (100, -30, 30),
                      (4800, -30, 30), (5000, -30, 30), (6000, -60, 30), (8000, -120, 30), (9600, -30, 30),
                      (12000, -300, 30), (15000, -30, 30), (16000, -120, 30)):
    turn = 2 * math.pi * hz / RATE  # the phase one frame turns: 16 steps across it
    tail = [r - ref for k in range(16) for r in readings(sine(hz, RATE if hz < 100 else RATE // 2, 16384, turn * k / 16))[-30:]]
    if low is None:
        print(f"  {hz:<8} Hz {min(tail):>6} {max(tail):>6}  falls below 12 Hz")
    else:
        print(f"  {hz:<8} Hz {min(tail):>6} {max(tail):>6}  allowed {low:>5} to {high:>4}  "
              f"{'holds' if low <= min(tail) and max(tail) <= high else 'FAILS'}{'' if low == -30 or hz < 100 else '  (MON-014)'}")

print("MON-014: a sine D Hz from a locked frequency, at half scale; its lowest reading over")
print("a whole beat, against 1 kHz")


def beat_low(hz, q, d):
    return min(readings(sine(hz + d, RATE + max(RATE // 2, round(RATE / (q * abs(d)))), 16384))[99:]) - ref


for hz, q, edge, limit in ((6000, 8, 1.5, -60), (8000, 6, 2.5, -120), (12000, 4, 4.0, -300), (16000, 3, 2.5, -120)):
    for d in (0.25, -0.25, edge / 2):
        show(f"  {hz} Hz, D = {d:g}", beat_low(hz, q, d), limit, 30)
    for d in (edge, -edge, 2 * edge):
        show(f"  {hz} Hz, D = {d:g}", beat_low(hz, q, d), -30, 30)
others = [(RATE * p / q, q) for q in range(3, 17) for p in range(1, q)
          if math.gcd(p, q) == 1 and 31.5 <= RATE * p / q <= 16000 and RATE * p / q not in (6000, 8000, 12000, 16000)]
lows = [min(min(min(readings(sine(hz, RATE // 2, 16384, 2 * math.pi * k / (16 * q)))[-30:]) for k in range(16)) - ref,
            beat_low(hz, q, 0.25)) for hz, q in others]
print(f"every other ratio of the rate with a denominator to 16, {len(others)} of them, locked and 0.25 Hz off")
show("  the lowest reading", min(lows), -30, 30)

print("MON-005: an offset of half scale for 12 s, alone and under a 1 kHz sine at -20 dB")
show("  alone", readings([16384] * (12 * RATE))[-1], FLOOR, FLOOR)
quiet = sine(1000, RATE, 3276.7)
show("  with the sine", readings([16384] * (11 * RATE) + [16384 + s for s in quiet])[-1], readings(quiet)[-1], readings(quiet)[-1])

print("MON-006: a 1 kHz sine with one polarity clipped to a quarter, and inverted")
clipped = [s if s > 0 else s // 4 for s in sine(1000, RATE)]
mean = sum(clipped[:48]) // 48
one = readings([s - mean for s in clipped])[-1]
other = readings([mean - s for s in clipped])[-1]
show("  difference", abs(one - other), 0, 50)
```

```output
MON-004 and MON-014: a sine at half scale; its lowest and highest reading over 16
phases, against 1 kHz
  5        Hz   -265   -199  falls below 12 Hz
  8        Hz   -128    -83  falls below 12 Hz
  12       Hz    -65    -35  allowed  -200 to  200  holds
  20       Hz    -24    -12  allowed  -200 to  200  holds
  31.5     Hz    -13     -2  allowed   -30 to   30  holds
  100      Hz     -1     -1  allowed   -30 to   30  holds
  4800     Hz    -27     11  allowed   -30 to   30  holds
  5000     Hz      0      1  allowed   -30 to   30  holds
  6000     Hz    -51     14  allowed   -60 to   30  holds  (MON-014)
  8000     Hz   -106     16  allowed  -120 to   30  holds  (MON-014)
  9600     Hz    -27     11  allowed   -30 to   30  holds
  12000    Hz   -281     18  allowed  -300 to   30  holds  (MON-014)
  15000    Hz     -4      5  allowed   -30 to   30  holds
  16000    Hz   -106     16  allowed  -120 to   30  holds  (MON-014)
MON-014: a sine D Hz from a locked frequency, at half scale; its lowest reading over
a whole beat, against 1 kHz
  6000 Hz, D = 0.25       -50  allowed    -60 to     30  holds
  6000 Hz, D = -0.25      -50  allowed    -60 to     30  holds
  6000 Hz, D = 0.75       -39  allowed    -60 to     30  holds
  6000 Hz, D = 1.5        -22  allowed    -30 to     30  holds
  6000 Hz, D = -1.5       -22  allowed    -30 to     30  holds
  6000 Hz, D = 3          -10  allowed    -30 to     30  holds
  8000 Hz, D = 0.25      -105  allowed   -120 to     30  holds
  8000 Hz, D = -0.25     -105  allowed   -120 to     30  holds
  8000 Hz, D = 1.25       -46  allowed   -120 to     30  holds
  8000 Hz, D = 2.5        -22  allowed    -30 to     30  holds
  8000 Hz, D = -2.5       -22  allowed    -30 to     30  holds
  8000 Hz, D = 5          -10  allowed    -30 to     30  holds
  12000 Hz, D = 0.25     -259  allowed   -300 to     30  holds
  12000 Hz, D = -0.25    -259  allowed   -300 to     30  holds
  12000 Hz, D = 2         -55  allowed   -300 to     30  holds
  12000 Hz, D = 4         -26  allowed    -30 to     30  holds
  12000 Hz, D = -4        -26  allowed    -30 to     30  holds
  12000 Hz, D = 8         -12  allowed    -30 to     30  holds
  16000 Hz, D = 0.25     -105  allowed   -120 to     30  holds
  16000 Hz, D = -0.25    -105  allowed   -120 to     30  holds
  16000 Hz, D = 1.25      -46  allowed   -120 to     30  holds
  16000 Hz, D = 2.5       -22  allowed    -30 to     30  holds
  16000 Hz, D = -2.5      -22  allowed    -30 to     30  holds
  16000 Hz, D = 5         -10  allowed    -30 to     30  holds
every other ratio of the rate with a denominator to 16, 23 of them, locked and 0.25 Hz off
  the lowest reading      -27  allowed    -30 to     30  holds
MON-005: an offset of half scale for 12 s, alone and under a 1 kHz sine at -20 dB
  alone                 -9000  allowed  -9000 to  -9000  holds
  with the sine         -2000  allowed  -2000 to  -2000  holds
MON-006: a 1 kHz sine with one polarity clipped to a quarter, and inverted
  difference                0  allowed      0 to     50  holds
```

## 5. Its limits

- A reading is the level at the end of its period, not the highest in it. The level falls
  0.09 dB in a period, so a burst reads up to that much lower by where it lands; the MON-002
  cell tries four places and prints the lowest and highest.
- A sine at exactly the rate divided by 3, 4, 6 or 8 is sampled at the same few points of
  every cycle, and by its phase those may miss its peaks: it reads up to 2.8 dB low at 12 kHz,
  1.1 at 8 and 16 kHz and 0.5 at 6 kHz (MON-014). A sine close by drifts across the points
  slowly, and the meter follows each dip: 0.25 Hz off it reads as low once in every beat, and
  it is back within MON-004 from 1.5 Hz off 6 kHz, 2.5 Hz off 8 and 16 kHz and 4 Hz off 12 kHz.
  The first draft of this page said that any other frequency reads true; a review swept it
  and it does not. At the 23 other ratios of the rate with a denominator to 16 the reading
  stays within MON-004, at 0.27 dB at worst. This is the sampling, not the detector, and only
  a rate change ahead of the detector removes it.
- A transient under 0.5 ms reads low by its shape (MON-012). A pulse held at full scale for 23
  frames reads 12.97 dB under a full-scale sine wherever it lands, two halves of opposite
  polarity 12.91, and a burst of a sine of 1 kHz or more at least 15.93.
- A full-wave detector reads both polarities alike, so MON-006 holds with nothing to spare
  or to tune: the 0 the cell prints is exact.
- Below 60 dB under full scale a sine is a few steps high and reads as the steps it became.
  The reading is within 0.05 dB to 60 dB down and 0.85 dB to 80; from 87 it is the floor.

## 6. What is open

1. **MON-004 at frequencies locked to the clock: decided.** The maintainer chose a Limit
   over a filter that raises the rate, and it is MON-014, whose figures are this page's.
2. **MON-013's figures: decided.** The maintainer chose to state what the model measures,
   and MON-013 now does.
3. **MON-012's "15 to 19 dB": decided.** It is the table's tolerance, and the model reads
   that burst 16.4 to 16.5 dB low. The maintainer accepted MON-012 as it stands.
4. **MON-014 beside a locked frequency, and MON-012 by shape: decided.** A review of
   2026-12-17 found both worded past what the model had measured. The maintainer chose to
   restate each from a sweep made here first (D-004, D-005).
