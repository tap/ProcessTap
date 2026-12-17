// Copyright 2026 Timothy Place
//
// The signal level monitor as its user holds it: one call for each of its three threads.
// Design: example/design/threads.md, the three calls (MON-U06).

#ifndef MONITOR_MONITOR_H
#define MONITOR_MONITOR_H

#include <array>
#include <cstddef>
#include <cstdint>

#include "monitor/block_queue.h"
#include "monitor/high_pass.h"
#include "monitor/mailbox.h"
#include "monitor/meter.h"
#include "monitor/reading.h"

namespace monitor {

/// What the interrupt hands over: 48 frames of one channel, a millisecond.
using block = std::array<std::int16_t, 48>;

/// The blocks that may wait for the measuring thread before one is dropped.
inline constexpr std::size_t blocks_waiting = 8;

/// The monitor. Every word two threads touch is inside its queue or its mailbox, and all its
/// memory is here, by value.
class level_monitor {
  public:
    /// The interrupt. Whether the block went in; one that did not is counted. It never waits.
    bool hand_over(const block& frames) noexcept {
        return m_queue.push(frames);
    }

    /// The measuring thread, at least every 8 ms. It measures every block that waits and posts
    /// a reading at the end of each period.
    void measure() noexcept {
        block frames;
        while (m_queue.pop(frames)) {
            for (const std::int16_t sample : frames) {
                std::int16_t level = 0;
                if (m_meter.process(m_filter.process(sample), level)) {
                    m_mailbox.post(reading{level, m_queue.dropped()});
                }
            }
        }
    }

    /// The reader. Whether a reading was posted since the last one taken; if so `newest` is
    /// it. It never waits.
    bool take(reading& newest) noexcept {
        return m_mailbox.take(newest);
    }

    /// As built. Before the interrupt is enabled, and not beside any other call.
    void reset() noexcept {
        m_queue.reset();
        m_mailbox.reset();
        m_filter.reset();
        m_meter.reset();
    }

  private:
    block_queue<block, blocks_waiting> m_queue;
    mailbox<reading> m_mailbox;
    high_pass m_filter;
    meter m_meter;
};

} // namespace monitor

#endif
