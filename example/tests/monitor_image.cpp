// Copyright 2026 Timothy Place
//
// The monitor as a target links it: one static monitor and its four calls, and nothing else.
// It is compiled and never run. tools/check_no_heap.py reads what this object needs from
// outside itself, and fails if that includes the allocator, an exception or run-time type
// information: MON-010, held by the compiler's own account of the code.
//
// @relation(MON-010, MON-U06, scope=file)

#include "monitor/monitor.h"

namespace {
monitor::level_monitor the_monitor;
}

extern "C" {

bool monitor_hand_over(const std::int16_t* frames) {
    monitor::block block;
    for (std::size_t i = 0; i < block.size(); ++i) {
        block[i] = frames[i];
    }
    return the_monitor.hand_over(block);
}

void monitor_measure() {
    the_monitor.measure();
}

bool monitor_take(std::int16_t* level, std::uint32_t* dropped) {
    monitor::reading newest{};
    const bool fresh = the_monitor.take(newest);
    *level = newest.level;
    *dropped = newest.dropped;
    return fresh;
}

void monitor_reset() {
    the_monitor.reset();
}

} // extern "C"
