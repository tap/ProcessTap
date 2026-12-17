// Copyright 2026 Timothy Place
//
// The meter: a quasi-peak detector and the scale that turns its level into a reading.
// Design: example/design/level.md, the detector (MON-U02) and the scale (MON-U03). The
// arithmetic is the design's model's, step for step; change neither alone.

#ifndef MONITOR_METER_H
#define MONITOR_METER_H

#include <cstdint>

#include "monitor/reading.h"

namespace monitor {

/// The base-2 logarithm of `value`, which is not 0, with 14 bits of fraction: the position
/// of the top bit, then one squaring a bit (MON-U03).
constexpr std::int32_t log2_q14(std::uint64_t value) noexcept {
    int top = 63;
    while (((value >> top) & 1u) == 0u) {
        --top;
    }
    std::uint64_t m = top <= 31 ? value << (31 - top) : value >> (top - 31); // [2^31, 2^32)
    std::int32_t fraction = 0;
    for (int bit = 0; bit < 14; ++bit) {
        m = (m * m) >> 31;
        fraction <<= 1;
        if ((m >> 32) != 0u) {
            fraction |= 1;
            m >>= 1;
        }
    }
    return (top << 14) | fraction;
}

/// A detector's level as a reading's: hundredths of a dB, never below the floor (MON-U03).
constexpr std::int16_t level_of(std::int64_t level) noexcept {
    constexpr std::int64_t zero = 742000; // log2_q14 of a full-scale sine's level
    if (level <= 0) {
        return floor_level;
    }
    const std::int64_t cdb = ((log2_q14(static_cast<std::uint64_t>(level)) - zero) * 9633 + (1 << 17)) >> 18;
    return cdb < floor_level ? floor_level : static_cast<std::int16_t>(cdb);
}

/// The peak programme meter: two levels that rise by a share of what they lack and fall at
/// 24 dB in 2.8 s, read once a period.
class meter {
  public:
    /// One frame of the high-pass's output. True at the end of a period, when `level` is
    /// given the reading's level.
    bool process(std::int32_t value, std::int16_t& level) noexcept {
        const std::int64_t size = (value < 0 ? -std::int64_t{value} : std::int64_t{value}) << 16;
        m_fast += size > m_fast ? (k_fast * (size - m_fast)) >> 15 : -((m_fast * k_release) >> 29);
        m_slow += size > m_slow ? (k_slow * (size - m_slow)) >> 15 : -((m_slow * k_release) >> 29);
        if (++m_frames < period) {
            return false;
        }
        m_frames = 0;
        level = level_of(m_fast + 4 * m_slow);
        return true;
    }

    void reset() noexcept {
        m_fast = 0;
        m_slow = 0;
        m_frames = 0;
    }

  private:
    static constexpr std::int64_t k_fast = 1024;     // Q0.15
    static constexpr std::int64_t k_slow = 225;      // Q0.15
    static constexpr std::int64_t k_release = 11037; // Q0.29: 24 dB in 2.8 s

    std::int64_t m_fast = 0;
    std::int64_t m_slow = 0;
    std::int32_t m_frames = 0;
};

} // namespace monitor

#endif
