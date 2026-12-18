// Copyright 2026 Timothy Place
//
// The scale's numbers, from the code, in the words of the design's cell (design/scale.md). The
// build runs this twice: once for its own verdict, and once under tools/check_design.py
// --printed-by, which fails when a line printed here is not a line of the design.

#include <cstdio>
#include <initializer_list>

#include "gauge/gauge.h"

namespace {

// @relation(GAU-001, GAU-002, GAU-U01, scope=function)
int the_scale() {
    int wrong = 0;
    for (const unsigned count : {0U, 20U, 21U, 2047U, 2048U, 4095U, 4096U, 65535U}) {
        std::printf("count %5u: %3u %%\n", count, gauge::percent(count));
    }
    for (unsigned count = 0; count <= 4095; ++count) {
        const long twice = 2L * 4095 * gauge::percent(count) - 200L * count;
        wrong += (twice > 4095 || twice < -4095) ? 1 : 0;
    }
    wrong += gauge::percent(0) != 0 || gauge::percent(4095) != 100 || gauge::percent(4096) != 100;
    std::printf("counts 0 to 4095 further than 0.5 from true: %d\n", wrong);
    return wrong;
}

} // namespace

int main() {
    return the_scale() == 0 ? 0 : 1;
}
