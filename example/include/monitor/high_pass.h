// Copyright 2026 Timothy Place
//
// The filter ahead of the meter. Design: example/design/level.md, the high-pass (MON-U01).
// The arithmetic is the design's model's, step for step; change neither alone.

#ifndef MONITOR_HIGH_PASS_H
#define MONITOR_HIGH_PASS_H

#include <cstdint>

namespace monitor {

/// A one-pole high-pass with its corner at 4 Hz: `h = R (h + x - x')`. Its output is the
/// sample times 4096 with its mean removed, inside 2^30 in size.
class high_pass {
  public:
    /// One frame. Any sample is in range.
    std::int32_t process(std::int16_t sample) noexcept {
        const std::int64_t step = (std::int64_t{sample} - m_last) * 4096;
        m_last = sample;
        // Rounded to nearest: >> on a negative value is an arithmetic shift on every target
        // this is built for, which is the model's floor.
        m_value = static_cast<std::int32_t>((k_r * (m_value + step) + (std::int64_t{1} << 30)) >> 31);
        return m_value;
    }

    void reset() noexcept {
        m_last = 0;
        m_value = 0;
    }

  private:
    static constexpr std::int64_t k_r = 2146359523; // exp(-2 pi 4 / 48000), Q0.31

    std::int32_t m_value = 0;
    std::int16_t m_last = 0;
};

} // namespace monitor

#endif
