// Copyright 2026 Timothy Place
//
// The threads' numbers, from the code: what the design's cell prints of MON-011 in time and of
// MON-010 in memory (example/design/threads.md, section 4), in the same words. The build
// runs this, and tools/check_design.py --printed-by fails when a line printed here is not a
// line of the design. The design's searches of every interleaving are of its model; what holds
// the code beside two real threads is threads_stress.cpp, under the thread sanitizer.

#include <cstdio>

#include "monitor/monitor.h"

namespace {

// The interrupt comes each millisecond; the measuring thread runs after each, but for one gap.
// @relation(MON-011, MON-U04, scope=function)
unsigned dropped_over(int gap_ms) {
    monitor::block_queue<monitor::block, monitor::blocks_waiting> queue;
    monitor::block frames{};
    for (int ms = 0; ms < 40; ++ms) {
        queue.push(frames);
        if (!(10 <= ms && ms < 9 + gap_ms)) {
            while (queue.pop(frames)) {
            }
        }
    }
    return queue.dropped();
}

// @relation(MON-010, MON-U06, scope=function)
void memory() {
    const std::size_t ring = sizeof(monitor::block_queue<monitor::block, monitor::blocks_waiting>);
    const std::size_t box = sizeof(monitor::mailbox<monitor::reading>);
    const std::size_t filter_and_meter = sizeof(monitor::high_pass) + sizeof(monitor::meter);
    std::printf("bytes: queue %zu, mailbox %zu, filter and meter %zu, in all %zu\n", ring, box, filter_and_meter,
                ring + box + filter_and_meter);
}

} // namespace

int main() {
    std::printf("blocks dropped when two runs of the measuring thread are this far apart\n");
    for (const int gap_ms : {1, 8, 9, 12, 20}) {
        std::printf("  %2d ms: %u\n", gap_ms, dropped_over(gap_ms));
    }
    memory();
    return 0;
}
