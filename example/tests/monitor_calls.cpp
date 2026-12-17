// Copyright 2026 Timothy Place
//
// The monitor's calls on one thread, where every count is exact: a reading for each period,
// the count of blocks dropped, what reset() restores, and a push that is refused at once.
// The review of 2026-12-17 changed the code four ways that the other tests let pass
// (example/reviews/2026-12-17.md, R3 to R6); each function here fails for one of them.

#include <chrono>
#include <cstdint>
#include <cstdio>

#include "monitor/monitor.h"

namespace {

int failures = 0;

void expect(bool holds, const char* what) {
    std::printf("%s: %s\n", what, holds ? "holds" : "FAILS");
    failures += holds ? 0 : 1;
}

monitor::block all(std::int16_t sample) {
    monitor::block frames;
    frames.fill(sample);
    return frames;
}

// Ten blocks are a period. Fifty periods one after another give fifty readings, one each.
// @relation(MON-008, MON-U06, scope=function)
void a_reading_each_period() {
    static monitor::level_monitor meter;
    meter.reset();
    monitor::reading newest{};
    int readings = 0;
    bool early = false;
    for (int period = 0; period < 50; ++period) {
        for (int ms = 0; ms < 10; ++ms) {
            early = early || meter.take(newest); // nothing is new inside a period
            meter.hand_over(all(1000));
            meter.measure();
        }
        readings += meter.take(newest) ? 1 : 0;
    }
    expect(readings == 50, "the report: fifty periods give fifty readings");
    expect(!early, "the report: no reading is new before its period ends");
}

// Thirteen blocks with the measuring thread away: eight wait, five are refused, and the
// next reading says five.
// @relation(MON-011, MON-U04, MON-U06, scope=function)
void the_count_of_blocks_dropped() {
    static monitor::level_monitor meter;
    meter.reset();
    int refused = 0;
    for (int ms = 0; ms < 13; ++ms) {
        refused += meter.hand_over(all(1000)) ? 0 : 1;
    }
    meter.measure();
    meter.hand_over(all(1000));
    meter.hand_over(all(1000)); // the tenth block measured: a period ends
    meter.measure();
    monitor::reading newest{};
    expect(refused == 5, "blocks lost: the ninth block onward is refused");
    expect(meter.take(newest) && newest.dropped == 5, "blocks lost: the reading carries the count, 5");
}

// Everything the monitor remembers is left in an awkward state, then reset() is called: a
// level near full scale, a filter charged by an offset, half a period counted, eight blocks
// waiting, five dropped and a reading posted and not taken.
// @relation(MON-007, MON-011, MON-U06, scope=function)
void after_reset() {
    static monitor::level_monitor meter;
    meter.reset();
    for (int ms = 0; ms < 25; ++ms) {
        meter.hand_over(all(30000));
        meter.measure();
    }
    for (int ms = 0; ms < 13; ++ms) {
        meter.hand_over(all(30000));
    }
    meter.reset();

    monitor::reading newest{0, 99};
    expect(!meter.take(newest), "after reset: no reading is new");
    meter.measure();
    expect(!meter.take(newest), "after reset: no block waits to be measured");
    for (int ms = 0; ms < 9; ++ms) {
        meter.hand_over(all(0));
        meter.measure();
    }
    expect(!meter.take(newest), "after reset: a period is counted from the start");
    meter.hand_over(all(0));
    meter.measure();
    const bool posted = meter.take(newest);
    expect(posted && newest.level == monitor::floor_level, "after reset: silence reads the floor");
    expect(posted && newest.dropped == 0, "after reset: no block is counted as dropped");
}

// MON-009 says the hand-over does not wait. A million pushes into a full ring, with nobody
// popping, each return at once: half a microsecond a push is allowed, hundreds of times what
// one takes; the review's push, which spun 100,000 times before giving up, took 28 s here.
// What this cannot see is a wait shorter than that allowance.
// @relation(MON-009, MON-U04, scope=function)
void a_refused_push_does_not_wait() {
    static monitor::block_queue<monitor::block, monitor::blocks_waiting> queue;
    queue.reset();
    for (std::size_t i = 0; i < monitor::blocks_waiting; ++i) {
        queue.push(all(0));
    }
    constexpr std::uint32_t pushes = 1000000;
    const auto start = std::chrono::steady_clock::now();
    bool went_in = false;
    for (std::uint32_t i = 0; i < pushes; ++i) {
        went_in = went_in || queue.push(all(0));
    }
    const auto taken = std::chrono::steady_clock::now() - start;
    expect(!went_in && queue.dropped() == pushes, "the interrupt: a full ring refuses and counts every push");
    expect(taken < std::chrono::milliseconds(500), "the interrupt: a million refused pushes take under half a second");
}

} // namespace

int main() {
    a_reading_each_period();
    the_count_of_blocks_dropped();
    after_reset();
    a_refused_push_does_not_wait();
    return failures == 0 ? 0 : 1;
}
