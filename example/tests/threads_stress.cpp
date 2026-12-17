// Copyright 2026 Timothy Place
//
// The queue, the mailbox and the monitor beside real threads. The design's model searched
// every interleaving of the algorithm (example/design/threads.md); this runs the code, where
// a memory order too weak for the algorithm would show, and CI runs it under the thread
// sanitizer. Each check is the model's: nothing torn, nothing out of order, nothing lost and
// not counted, the newest value taken.

#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <thread>

#include "monitor/monitor.h"

namespace {

int failures = 0;

void expect(bool holds, const char* what) {
    std::printf("%s: %s\n", what, holds ? "holds" : "FAILS");
    failures += holds ? 0 : 1;
}

using words = std::array<std::uint32_t, 12>;

bool whole(const words& value) {
    for (const std::uint32_t word : value) {
        if (word != value[0]) {
            return false;
        }
    }
    return true;
}

words all(std::uint32_t number) {
    words value;
    value.fill(number);
    return value;
}

// @relation(MON-009, MON-011, MON-U04, scope=function)
void the_queue() {
    constexpr std::uint32_t pushes = 200000;
    monitor::block_queue<words, 8> queue;
    std::atomic<bool> done{false};
    std::uint32_t popped = 0;
    bool torn = false;
    bool ordered = true;
    std::thread popper([&] {
        words value{};
        std::uint32_t last = 0;
        for (bool more = true; more;) {
            more = !done.load();
            while (queue.pop(value)) {
                torn = torn || !whole(value);
                ordered = ordered && value[0] > last;
                last = value[0];
                ++popped;
            }
            if (popped % 7 == 0) {
                std::this_thread::yield(); // now and then it is late, so that blocks drop
            }
        }
    });
    for (std::uint32_t number = 1; number <= pushes; ++number) {
        queue.push(all(number));
    }
    done.store(true);
    popper.join();
    expect(!torn, "the queue: no block is popped torn");
    expect(ordered, "the queue: blocks come out in order and once");
    expect(popped + queue.dropped() == pushes, "the queue: every block pushed is popped or counted");
}

// @relation(MON-008, MON-U05, scope=function)
void the_mailbox() {
    constexpr std::uint32_t posts = 200000;
    monitor::mailbox<words> box;
    std::atomic<bool> done{false};
    bool torn = false;
    bool newer = true;
    std::uint32_t last = 0;
    std::thread taker([&] {
        words value{};
        for (bool more = true; more;) {
            more = !done.load();
            while (box.take(value)) {
                torn = torn || !whole(value);
                newer = newer && value[0] > last;
                last = value[0];
            }
        }
    });
    for (std::uint32_t number = 1; number <= posts; ++number) {
        box.post(all(number));
    }
    done.store(true);
    taker.join();
    words value{};
    expect(!torn, "the mailbox: no value is taken torn");
    expect(newer, "the mailbox: each value taken is newer than the last");
    expect(last == posts, "the mailbox: the last value posted is taken");
    expect(!box.take(value), "the mailbox: nothing is new once it is taken");
}

// A second of a 1 kHz sine at full scale through the three calls, each on its own thread.
// @relation(MON-001, MON-008, MON-010, MON-011, MON-U06, scope=function)
void the_monitor() {
    static monitor::level_monitor meter; // static: all its memory has a size the compiler knows
    static_assert(sizeof(meter) <= 848, "the design's 840 bytes, and what alignment adds");
    std::atomic<bool> done{false};
    std::atomic<bool> measured{false};
    monitor::reading newest{monitor::floor_level, 0};
    int taken = 0;
    std::thread measuring([&] {
        for (bool more = true; more;) {
            more = !done.load();
            meter.measure();
        }
    });
    std::thread reader([&] {
        for (bool more = true; more;) {
            more = !measured.load();
            taken += meter.take(newest) ? 1 : 0;
        }
    });
    std::uint32_t refused = 0;
    for (int ms = 0; ms < 1000; ++ms) {
        monitor::block frames;
        for (int i = 0; i < 48; ++i) {
            const double turn = 2 * 3.141592653589793 * 1000 * (ms * 48 + i) / monitor::rate;
            frames[static_cast<std::size_t>(i)] = static_cast<std::int16_t>(std::nearbyint(32767 * std::sin(turn)));
        }
        while (!meter.hand_over(frames)) { // the test waits where an interrupt could not,
            ++refused;                     // so that the last reading is of the whole second
            std::this_thread::yield();
        }
    }
    done.store(true);
    measuring.join();
    measured.store(true); // the reader's last take is after the last reading is posted
    reader.join();
    expect(taken > 0 && newest.level == 0, "the monitor: a full-scale sine reads 0 on the reader's thread");
    expect(newest.dropped == refused, "the monitor: the reading carries the count of blocks refused");
}

} // namespace

int main() {
    the_queue();
    the_mailbox();
    the_monitor();
    return failures == 0 ? 0 : 1;
}
