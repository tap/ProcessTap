<!-- Copyright 2026 Timothy Place -->
# The threads: a block in, a reading out

This is the detailed design of how the monitor's three threads meet: the interrupt that hands
over blocks, the thread that measures them, and the thread that reads the level. It was written
before the code. Its model runs in this page and tries every order in which two threads'
accesses to shared memory can fall, so each claim below of the kind "never" is a search that
found no counter-example, and `tools/check_design.py` runs the searches again.

The model has a limit that matters and it is stated first: it runs the steps in one order at a
time, as if memory were a single list both threads see alike. It finds a wrong algorithm. It
does not find a right algorithm coded with too weak a memory order; the thread sanitizer, run
on the code, is there for that.

## 1. Where it sits

The architecture model (`example/model/monitor.sysml`) has five messages that cross between
its three threads, through two parts. `handOver`, `pop` and `count` meet in `BlockQueue`;
`post` and `take` meet in `Mailbox`; `LevelMonitor` owns both and gives each thread its one call. The arithmetic between
the queue and the mailbox is the other design's (`level.md`), and runs on the measuring thread
alone.

## 2. The units

<a id="MON-U04"></a>
### The queue (MON-U04)
- Part: `BlockQueue`
- Where: `example/include/monitor/block_queue.h`
- Answers: MON-009, MON-011
- Interface: `push(block)` from the interrupt, which returns whether the block went in;
  `pop(block)` from the measuring thread, which returns whether there was one; `dropped()`.
- Ranges: a ring whose size is a power of two; the monitor makes it 8 blocks of 48 samples.
  One thread pushes and one pops.
- What it keeps: the ring, `head` (written by the popper), `tail` and `dropped` (written by
  the pusher), each a 32-bit atomic that only counts up.
- Its arithmetic: a push is two loads, 48 copies and one store, or three loads and one store
  when it drops. No loop depends on the other thread.

<a id="MON-U05"></a>
### The mailbox (MON-U05)
- Part: `Mailbox`
- Where: `example/include/monitor/mailbox.h`
- Answers: MON-008
- Interface: `post(value)` from one thread; `take(value)` from one other, which returns
  whether a value was posted since it last took one.
- Ranges: a value that can be copied byte by byte. One thread posts and one takes.
- What it keeps: three slots; one atomic word, `middle`, that names a slot and says whether
  it is fresh; and for each side the name of its own slot, which only that side touches.
- Its arithmetic: a post is a copy and one atomic exchange; a take is one load, and when the
  middle is fresh one exchange and a copy.

<a id="MON-U06"></a>
### The three calls (MON-U06)
- Part: `LevelMonitor`
- Where: `example/include/monitor/monitor.h`
- Answers: MON-008, MON-010, MON-011
- Interface: `hand_over(block)` for the interrupt; `measure()` for the measuring thread, which
  pops every block that waits, measures it, and posts a reading at the end of each period;
  `take(reading)` for the reader; `reset()`, before the interrupt is enabled.
- Ranges: `measure()` is to be called at least every 8 ms; later, blocks drop (MON-011).
- What it keeps: the four parts, by value. Nothing else, and nothing whose size is not a
  constant.
- Its arithmetic: none of its own. It sets the ring at 8 blocks, unpacks each block into its
  samples, which it measures as if adjacent, and builds each reading from the meter's level
  and the queue's `dropped()` as it is posted: a count the interrupt writes and this thread
  reads, one atomic word.

## 3. The design and why

**The search.** A thread is written as the steps it takes, one access to shared memory a
step, and the search runs two of them in every order, stopping where it has been before. A
block or a reading is copied in two halves, so that one caught half-written shows as two
halves that differ.

```python
# @design(MON-U04, MON-U05)
class Broken(Exception):
    pass


def explore(make, at_end):
    """Run the threads make() returns in every order. A thread is a generator, and a step is
    what it does up to its next `yield`. Returns how many distinct states were reached."""
    seen, stack = set(), [()]
    while stack:
        schedule = stack.pop()
        memory, threads = make()
        for i in schedule:
            next(threads[i], None)
        places = [t.gi_frame and (t.gi_frame.f_lasti, sorted(t.gi_frame.f_locals.items(), key=str)) for t in threads]
        if repr((memory, places)) in seen:
            continue
        seen.add(repr((memory, places)))
        running = [i for i, t in enumerate(threads) if t.gi_frame is not None]
        if not running:
            at_end(memory)
        stack.extend(schedule + (i,) for i in running)
    return len(seen)


def search(make, at_end=lambda memory: None):
    try:
        return f"holds in each of {explore(make, at_end)} states"
    except Broken as broken:
        return f"FAILS: {broken}"
```

**The queue** is the ring of Lamport ("Specifying Concurrent Program Modules", *ACM TOPLAS*,
1983): the pusher alone writes `tail`, the popper alone writes `head`, and each reads the
other's once a call. The one rule that makes it right is the order of a push: the block is
copied first and `tail` is stored last, so the popper cannot see a block before it is whole.
The last line of the cell is the same queue with those two swapped. A full ring drops the new
block, not the oldest: the oldest may be under the popper's hands.

The search uses a ring of 2 and six blocks, enough for the ring to fill, drain and wrap. It
checks that no block is torn, that blocks come out in order and once, and that every block
pushed is popped, waiting or counted.

```python
# @design(MON-U04)
SIZE = 2


def push_all(m, blocks, tail_first):
    tail = 0
    for value in range(1, blocks + 1):
        head = m["head"]; yield
        if tail - head == SIZE:
            m["dropped"] += 1; yield
            continue
        if tail_first:
            m["tail"] = tail + 1; yield
        m["ring"][tail % SIZE][0] = value; yield
        m["ring"][tail % SIZE][1] = value; yield
        if not tail_first:
            m["tail"] = tail + 1; yield
        tail += 1


def pop_some(m, calls):
    head = 0
    for _ in range(calls):
        tail = m["tail"]; yield
        if head == tail:
            continue
        first = m["ring"][head % SIZE][0]; yield
        second = m["ring"][head % SIZE][1]; yield
        if first != second:
            raise Broken(f"a block was popped torn, its halves {first} and {second}")
        m["popped"].append(first)
        head += 1
        m["head"] = head; yield


def queue(blocks, calls, tail_first=False):
    def make():
        m = {"head": 0, "tail": 0, "dropped": 0, "ring": [[0, 0] for _ in range(SIZE)], "popped": []}
        return m, [push_all(m, blocks, tail_first), pop_some(m, calls)]

    def at_end(m):
        if m["popped"] != sorted(set(m["popped"])):
            raise Broken(f"popped out of order or twice: {m['popped']}")
        if len(m["popped"]) + m["tail"] - m["head"] + m["dropped"] != blocks:
            raise Broken("a block was lost and not counted")
        most[0] = max(most[0], m["dropped"])

    most = [0]
    found = search(make, at_end)
    return found + f"; at most {most[0]} dropped" if found.startswith("holds") else found


print("6 blocks, 6 pops:      ", queue(6, 6))
print("tail stored first:     ", queue(6, 6, tail_first=True))
```

```output
6 blocks, 6 pops:       holds in each of 6535 states; at most 4 dropped
tail stored first:      FAILS: a block was popped torn, its halves 0 and 1
```

**The mailbox** is a triple buffer (the scheme is Simpson's, "Four-slot fully asynchronous
communication mechanism", *IEE Proceedings E*, 1990, reduced to three slots by an atomic
exchange). Each side owns a slot and the third is in the middle. A post fills its own slot
and exchanges it with the middle, marking it fresh; a take, when the middle is fresh,
exchanges its own slot for it. Neither side ever holds the slot the other is using, and
neither waits.

The freshness mark is what the first draft lacked. A take that exchanges without looking gets
back the slot it gave up last time, and reads an old value as new: the cell's last line. The
search checks that no reading is torn, that a take gives the newest value posted when it
exchanged, and that it says "nothing new" only when that is so.

```python
# @design(MON-U05)
def post_all(m, values):
    mine = 0
    for value in range(1, values + 1):
        m["slots"][mine][0] = value; yield
        m["slots"][mine][1] = value; yield
        mine, m["middle"], m["newest"] = m["middle"][0], (mine, True), value; yield  # one exchange


def take_some(m, calls, look_first):
    mine, last = 2, 0
    for _ in range(calls):
        if look_first:
            fresh, newest = m["middle"][1], m["newest"]; yield
            if not fresh:
                if newest != last:
                    raise Broken("a take said 'nothing new' when there was")
                continue
        mine, m["middle"], newest = m["middle"][0], (mine, False), m["newest"]; yield  # one exchange
        first = m["slots"][mine][0]; yield
        second = m["slots"][mine][1]; yield
        if first != second:
            raise Broken(f"a reading was taken torn, its halves {first} and {second}")
        if first != newest:
            raise Broken(f"a take gave {first} when the newest posted was {newest}")
        last = first


def mailbox(values, calls, look_first=True):
    def make():
        m = {"middle": (1, False), "slots": [[0, 0] for _ in range(3)], "newest": 0}
        return m, [post_all(m, values), take_some(m, calls, look_first)]

    return search(make)


print("4 posts, 4 takes:      ", mailbox(4, 4))
print("a take that never looks:", mailbox(4, 4, look_first=False))
```

```output
4 posts, 4 takes:       holds in each of 1080 states
a take that never looks: FAILS: a take gave 0 when the newest posted was 1
```

**The three calls** add no shared memory of their own, which is the design: every word two
threads touch is inside the queue or the mailbox, where the searches above cover it. The
count of dropped blocks crosses as one atomic the interrupt writes and `measure()` reads.

## 4. What the model measures

The code is held to this cell: `example/tests/threads_numbers.cpp` prints the same lines from
the C++, and the build fails when one is not a line here. It did so once: the first draft of
this page gave the mailbox 28 bytes and the code has 36, since each side keeps the name of its
own slot. The searches above are of the model alone; beside real threads the code is run by
`example/tests/threads_stress.cpp`, under the thread sanitizer.

What MON-011 states in time, and what MON-010 costs in memory. The interrupt comes each
millisecond; the measuring thread, which otherwise runs after each interrupt, misses some of
its turns.

```python
# @design(MON-U04, MON-U06)
def dropped_over(gap_ms, ring=8):
    waiting = dropped = 0
    for ms in range(40):
        if waiting == ring:
            dropped += 1
        else:
            waiting += 1
        if not 10 <= ms < 9 + gap_ms:
            waiting = 0  # measure() pops every block that waits
    return dropped


print("blocks dropped when two runs of the measuring thread are this far apart")
for gap_ms in (1, 8, 9, 12, 20):
    print(f"  {gap_ms:>2} ms: {dropped_over(gap_ms)}")

ring = 8 * 48 * 2 + 3 * 4
box = 3 * 8 + 4 + 2 * 4  # a reading is 8 bytes aligned; the middle word; each side's own slot
filter_and_meter = 8 + (2 * 8 + 8)
print(f"bytes: queue {ring}, mailbox {box}, filter and meter {filter_and_meter}, in all {ring + box + filter_and_meter}")
```

```output
blocks dropped when two runs of the measuring thread are this far apart
   1 ms: 0
   8 ms: 0
   9 ms: 1
  12 ms: 4
  20 ms: 12
bytes: queue 780, mailbox 36, filter and meter 32, in all 848
```

## 5. Its limits

- One thread to a side. Two interrupts pushing, or two readers taking, break both parts, and
  nothing in the code can tell.
- The searches are of a ring of 2 and of a handful of calls. They cover filling, draining
  and wrapping, and every state those reach; they are not a proof for any number of calls.
- The memory orders are the code's to get right (see the top of this page): `tail` and `head`
  are stored with release and read with acquire, the mailbox's exchange is acquire and
  release both, and `dropped` needs no order.
- The target must exchange a 32-bit word atomically without a lock, which a Cortex-M0 does
  not. The code refuses to compile where it cannot.
- The count of dropped blocks in a reading may run ahead of the gap it reports: up to 8
  blocks that were queued before the drop are still to be measured.
- When the measuring thread is late, its readings are late too, and arrive together. The
  reader sees the newest, as MON-008 says, and not how old it is.
- `reset()` is not safe beside any other call.

## 6. What is open

Nothing needs a decision. Two things the reader of MON-011 may want to know: it says blocks
drop when the thread "does not run for more than 8 ms", and the model agrees to the
millisecond (two runs 8 ms apart, none; 9 ms apart, one); and the monitor's memory, 848 bytes, is small
enough that the ring could be made longer if 8 ms proves short on a real target.
