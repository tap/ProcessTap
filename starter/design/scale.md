<!-- Copyright 2026 Timothy Place -->
# The scale: from a count to a percentage

The starter's one design, in the shape `tools/check_design.py` holds. Replace it with yours.

## 1. Where it sits

The model (`model/gauge.sysml`) has one part that computes, `Scale`. This is its design.

## 2. The units

<a id="GAU-U01"></a>
### The percentage (GAU-U01)
- Part: `Scale`
- Where: `include/gauge/scale.h`
- Answers: GAU-001, GAU-002
- Interface: an unsigned count in, a whole percentage out.
- Ranges: any count; above 4095 the answer is 100.
- What it keeps: nothing.
- Its arithmetic: one multiply and one divide in 32 bits, rounded to nearest.

## 3. The design and why

The nearest whole percentage of `count * 100 / 4095` is `(count * 200 + 4095) / 8190` in
integers. The largest product is 4094 times 200, far inside 32 bits.

## 4. What the model measures

```python
# @design(GAU-U01)
def percent(count):
    return 100 if count >= 4095 else (count * 200 + 4095) // 8190

for count in (0, 20, 21, 2047, 2048, 4095, 4096, 65535):
    print(f"count {count:5d}: {percent(count):3d} %")
wrong = sum(abs(percent(c) - c * 100 / 4095) > 0.5 for c in range(4096))
wrong += percent(0) != 0 or percent(4095) != 100 or percent(4096) != 100
print(f"counts 0 to 4095 further than 0.5 from true: {wrong}")
```

```output
count     0:   0 %
count    20:   0 %
count    21:   1 %
count  2047:  50 %
count  2048:  50 %
count  4095: 100 %
count  4096: 100 %
count 65535: 100 %
counts 0 to 4095 further than 0.5 from true: 0
```

## 5. Its limits

A count out of range reads 100 and the fault is not reported (GAU-002).

## 6. What is open

Nothing.
