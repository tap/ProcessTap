// Copyright 2026 Timothy Place
//
// What the monitor reports. Design: example/design/level.md, the scale (MON-U03).

#ifndef MONITOR_READING_H
#define MONITOR_READING_H

#include <cstdint>

namespace monitor {

/// The frames a second the monitor is built for, the frames of a period, and the floor: the
/// least level a reading gives, in hundredths of a dB.
inline constexpr int rate = 48000;
inline constexpr int period = 480;
inline constexpr std::int16_t floor_level = -9000;

/// A level in hundredths of a dB, 0 the reading of a sine with its peaks at full scale, and
/// the count of blocks dropped since reset.
struct reading {
    std::int16_t level;
    std::uint32_t dropped;
};

} // namespace monitor

#endif
