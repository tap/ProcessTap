// Copyright 2026 Timothy Place
#ifndef GAUGE_SCALE_H
#define GAUGE_SCALE_H

namespace gauge {

constexpr unsigned full_count = 4095;

// GAU-U01: the nearest whole percentage of a count, and 100 for a count out of range.
constexpr unsigned percent(unsigned count) {
    return count >= full_count ? 100U : (count * 200U + full_count) / (2U * full_count);
}

} // namespace gauge

#endif
