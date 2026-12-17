// Copyright 2026 Timothy Place
//
// The level's numbers, from the code. Each function drives the high-pass and the meter with
// the signal a requirement names and prints what the design's cell prints for it
// (example/design/level.md, section 4), in the same words. The build runs this and fails when
// a row reads FAILS, and tools/check_design.py --printed-by fails when a line printed here is
// not a line of the design. So the code and the model are held to each other by every number
// the maintainer reviewed, and by the first line, which no two different arithmetics share.

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

#include "monitor/high_pass.h"
#include "monitor/meter.h"

namespace {

using samples = std::vector<std::int16_t>;

constexpr double pi = 3.141592653589793;
int failures = 0;

// Python's round(): to nearest, a tie to even. The default rounding mode is that.
std::int16_t rounded(double x) {
    return static_cast<std::int16_t>(std::nearbyint(x));
}

samples sine(double hz, int frames, double peak = 32767, double phase = 0.0) {
    samples out;
    for (int i = 0; i < frames; ++i) {
        out.push_back(rounded(peak * std::sin(2 * pi * hz * i / monitor::rate + phase)));
    }
    return out;
}

samples joined(samples a, const samples& b) {
    a.insert(a.end(), b.begin(), b.end());
    return a;
}

std::vector<int> readings(const samples& in) {
    monitor::high_pass filter;
    monitor::meter meter;
    std::vector<int> out;
    for (const std::int16_t sample : in) {
        std::int16_t level = 0;
        if (meter.process(filter.process(sample), level)) {
            out.push_back(level);
        }
    }
    return out;
}

double below(int db) {
    return 32767 * std::pow(10.0, -db / 20.0);
}

void show(const std::string& name, long got, long low, long high) {
    const bool holds = low <= got && got <= high;
    failures += holds ? 0 : 1;
    std::printf("%-22s%7ld  allowed %6ld to %6ld  %s\n", name.c_str(), got, low, high, holds ? "holds" : "FAILS");
}

// The model's arithmetic, whole: a second of noise through both units.
// @relation(MON-U01, MON-U02, MON-U03, scope=function)
void fingerprint() {
    samples noise;
    std::uint32_t x = 1;
    for (int i = 0; i < monitor::rate; ++i) {
        x = (x * 1103515245u + 12345u) & 0x7FFFFFFFu;
        noise.push_back(static_cast<std::int16_t>(static_cast<int>(x >> 15) - 32768));
    }
    monitor::high_pass filter;
    long long filtered = 0;
    for (const std::int16_t sample : noise) {
        filtered += filter.process(sample);
    }
    long long weighted = 0;
    const std::vector<int> levels = readings(noise);
    for (std::size_t i = 0; i < levels.size(); ++i) {
        weighted += static_cast<long long>(i + 1) * levels[i];
    }
    std::printf("noise for a second: %lld %lld\n", filtered, weighted);
}

// @relation(MON-001, MON-007, MON-013, scope=function)
void the_scale_and_low_levels() {
    std::printf("MON-001 and MON-013: a 1 kHz sine, its peaks L dB below full scale\n");
    int low[96] = {};
    for (int db = 0; db < 96; ++db) {
        low[db] = readings(sine(1000, monitor::rate / 2, below(db))).back();
    }
    for (const int db : {0, 10, 20, 30, 40}) {
        show("  L = " + std::to_string(db), low[db], -100 * db - 30, -100 * db + 30);
    }
    std::printf("the reading furthest from the level, at each whole dB of a range\n");
    const int ranges[3][3] = {{0, 40, 30}, {40, 60, 10}, {60, 80, 100}};
    for (const auto& range : ranges) {
        int worst = range[0];
        for (int db = range[0]; db <= range[1]; ++db) {
            if (std::abs(low[db] + 100 * db) > std::abs(low[worst] + 100 * worst)) {
                worst = db;
            }
        }
        show("  L = " + std::to_string(range[0]) + " to " + std::to_string(range[1]), low[worst] + 100 * worst, -range[2],
             range[2]);
    }
    int rises = 0;
    int first_floor = 96;
    for (int db = 95; db >= 0; --db) {
        rises += db < 95 && low[db + 1] > low[db] ? 1 : 0;
        first_floor = low[db] == monitor::floor_level ? db : first_floor;
    }
    failures += rises;
    std::printf("readings that rise as the level falls, L = 0 to 95: %d\n", rises);
    std::printf("the first L that reads the floor: %d\n", first_floor);
}

// @relation(MON-002, MON-012, scope=function)
void bursts() {
    std::printf("MON-002: the highest reading of a burst, below the same sine's steady reading\n");
    struct row {
        int hz;
        const char* ms;
        int frames;
        int low;
        int tolerance;
    };
    const row table[] = {{5000, "100", 4800, 0, 50}, {5000, "10", 480, 200, 50}, {5000, "5", 240, 400, 75},
                         {5000, "1.5", 72, 900, 100}, {10000, "0.5", 24, 1700, 200}};
    for (const row& r : table) {
        const int steady = readings(sine(r.hz, monitor::rate / 2)).back();
        int least = 0;
        int most = 0;
        for (const std::size_t lead : {0u, 120u, 240u, 479u}) {
            const std::vector<int> got = readings(joined(joined(samples(lead, 0), sine(r.hz, r.frames)), samples(960, 0)));
            const int reads = *std::max_element(got.begin(), got.end()) - steady;
            least = lead == 0u ? reads : std::min(least, reads);
            most = lead == 0u ? reads : std::max(most, reads);
        }
        const std::string name = "  " + std::to_string(r.hz) + " Hz, " + r.ms + " ms";
        show(name, least, -r.low - r.tolerance, -r.low + r.tolerance);
        show(name, most, -r.low - r.tolerance, -r.low + r.tolerance);
    }
    std::printf("MON-012: a burst of 10 kHz for 0.25 ms, below the same sine's steady reading\n");
    const std::vector<int> brief = readings(joined(sine(10000, 12), samples(960, 0)));
    show("  10000 Hz, 0.25 ms", *std::max_element(brief.begin(), brief.end()) - readings(sine(10000, monitor::rate / 2)).back(),
         monitor::floor_level, -1500);

    std::printf("MON-012: 23 frames at full scale after silence, the highest reading wherever they land\n");
    const auto highest = [](const samples& shape, std::size_t lead) {
        const std::vector<int> got = readings(joined(joined(samples(lead, 0), shape), samples(960, 0)));
        return *std::max_element(got.begin(), got.end());
    };
    samples alternating;
    samples halves;
    for (int i = 0; i < 23; ++i) {
        alternating.push_back(i % 2 != 0 ? std::int16_t{32767} : std::int16_t{-32768});
        halves.push_back(i < 11 ? std::int16_t{-32768} : std::int16_t{32767});
    }
    const std::pair<const char*, samples> shapes[] = {
        {"  one polarity", samples(23, 32767)}, {"  alternating", alternating}, {"  two halves", halves}};
    for (const auto& shape : shapes) {
        int top = monitor::floor_level;
        for (std::size_t lead = 0; lead < 480; ++lead) {
            top = std::max(top, highest(shape.second, lead));
        }
        show(shape.first, top, monitor::floor_level, -1250);
    }
    for (const int hz : {1000, 8000, 12000}) {
        int top = monitor::floor_level;
        for (int k = 0; k < 16; ++k) {
            for (std::size_t lead = 0; lead < 480; lead += 60) {
                top = std::max(top, highest(sine(hz, 23, 32767, 2 * pi * k / 16), lead));
            }
        }
        show("  a sine of " + std::to_string(hz) + " Hz", top, monitor::floor_level, -1500);
    }
}

// @relation(MON-003, scope=function)
void the_return() {
    std::printf("MON-003: the return from a 1 kHz sine, frames to fall each 6 dB\n");
    const std::vector<int> all = readings(joined(sine(1000, monitor::rate), samples(3u * monitor::rate, 0)));
    const std::vector<int> fall(all.begin() + 99, all.end());
    long marks[5] = {};
    for (int k = 0; k < 5; ++k) {
        const auto at = std::find_if(fall.begin(), fall.end(), [&](int r) { return r <= fall[0] - 600 * k; });
        marks[k] = (at - fall.begin()) * monitor::period;
    }
    for (int k = 1; k < 5; ++k) {
        show("  " + std::to_string(6 * k - 6) + " to " + std::to_string(6 * k) + " dB", marks[k] - marks[k - 1], 28800, 38400);
    }
    show("  24 dB", marks[4], 120000, 148800);
}

// @relation(MON-004, MON-014, scope=function)
void across_frequency() {
    std::printf("MON-004 and MON-014: a sine at half scale; its lowest and highest reading over 16\n");
    std::printf("phases, against 1 kHz\n");
    struct row {
        const char* name;
        double hz;
        int low;
        int high;
    };
    const row table[] = {{"5", 5, 0, 0}, {"8", 8, 0, 0}, {"12", 12, -200, 200}, {"20", 20, -200, 200},
                         {"31.5", 31.5, -30, 30}, {"100", 100, -30, 30}, {"4800", 4800, -30, 30},
                         {"5000", 5000, -30, 30}, {"6000", 6000, -60, 30}, {"8000", 8000, -120, 30},
                         {"9600", 9600, -30, 30}, {"12000", 12000, -300, 30}, {"15000", 15000, -30, 30},
                         {"16000", 16000, -120, 30}};
    const int ref = readings(sine(1000, monitor::rate, 16384)).back();
    int last_low = 0;
    for (const row& r : table) {
        const double turn = 2 * pi * r.hz / monitor::rate;
        int least = 0;
        int most = 0;
        for (int k = 0; k < 16; ++k) {
            const std::vector<int> got = readings(sine(r.hz, r.hz < 100 ? monitor::rate : monitor::rate / 2, 16384, turn * k / 16));
            for (auto at = got.end() - 30; at != got.end(); ++at) {
                least = k == 0 && at == got.end() - 30 ? *at - ref : std::min(least, *at - ref);
                most = k == 0 && at == got.end() - 30 ? *at - ref : std::max(most, *at - ref);
            }
        }
        if (r.low == 0) { // below 12 Hz: it falls as the frequency does, which the rows' order shows
            failures += r.hz > 5 && least < last_low ? 1 : 0;
            last_low = least;
            std::printf("  %-8s Hz %6d %6d  falls below 12 Hz\n", r.name, least, most);
        }
        else {
            const bool holds = r.low <= least && most <= r.high;
            failures += holds ? 0 : 1;
            std::printf("  %-8s Hz %6d %6d  allowed %5d to %4d  %s%s\n", r.name, least, most, r.low, r.high,
                        holds ? "holds" : "FAILS", r.low == -30 || r.hz < 100 ? "" : "  (MON-014)");
        }
    }
}

// The lowest reading of a sine `d` Hz from `hz`, a frequency the rate divided by `q`, over a
// whole beat after its first second, against `ref`.
int beat_low(double hz, int q, double d, int ref) {
    const int beat = static_cast<int>(std::nearbyint(monitor::rate / (q * std::fabs(d))));
    const std::vector<int> got = readings(sine(hz + d, monitor::rate + std::max(monitor::rate / 2, beat), 16384));
    return *std::min_element(got.begin() + 99, got.end()) - ref;
}

int gcd(int a, int b) {
    return b == 0 ? a : gcd(b, a % b);
}

// @relation(MON-004, MON-014, scope=function)
void beside_a_locked_frequency() {
    std::printf("MON-014: a sine D Hz from a locked frequency, at half scale; its lowest reading over\n");
    std::printf("a whole beat, against 1 kHz\n");
    const int ref = readings(sine(1000, monitor::rate, 16384)).back();
    struct row {
        int hz;
        int q;
        double edge;
        int limit;
    };
    const row table[] = {{6000, 8, 1.5, -60}, {8000, 6, 2.5, -120}, {12000, 4, 4.0, -300}, {16000, 3, 2.5, -120}};
    char name[40];
    for (const row& r : table) {
        const double offsets[] = {0.25, -0.25, r.edge / 2, r.edge, -r.edge, 2 * r.edge};
        for (int i = 0; i < 6; ++i) {
            std::snprintf(name, sizeof name, "  %d Hz, D = %g", r.hz, offsets[i]);
            show(name, beat_low(r.hz, r.q, offsets[i], ref), i < 3 ? r.limit : -30, 30);
        }
    }
    int count = 0;
    int lowest = 0;
    for (int q = 3; q < 17; ++q) {
        for (int p = 1; p < q; ++p) {
            const double hz = static_cast<double>(monitor::rate) * p / q;
            if (gcd(p, q) != 1 || hz < 31.5 || hz > 16000 || hz == 6000 || hz == 8000 || hz == 12000 || hz == 16000) {
                continue;
            }
            ++count;
            for (int k = 0; k < 16; ++k) {
                const std::vector<int> got = readings(sine(hz, monitor::rate / 2, 16384, 2 * pi * k / (16 * q)));
                lowest = std::min(lowest, *std::min_element(got.end() - 30, got.end()) - ref);
            }
            lowest = std::min(lowest, beat_low(hz, q, 0.25, ref));
        }
    }
    std::printf("every other ratio of the rate with a denominator to 16, %d of them, locked and 0.25 Hz off\n", count);
    show("  the lowest reading", lowest, -30, 30);
}

// @relation(MON-005, scope=function)
void a_constant_offset() {
    std::printf("MON-005: an offset of half scale for 12 s, alone and under a 1 kHz sine at -20 dB\n");
    show("  alone", readings(samples(12u * monitor::rate, 16384)).back(), monitor::floor_level, monitor::floor_level);
    const samples quiet = sine(1000, monitor::rate, 3276.7);
    samples lifted = quiet;
    for (std::int16_t& sample : lifted) {
        sample = static_cast<std::int16_t>(sample + 16384);
    }
    const int alone = readings(quiet).back();
    show("  with the sine", readings(joined(samples(11u * monitor::rate, 16384), lifted)).back(), alone, alone);
}

// @relation(MON-006, scope=function)
void either_polarity() {
    std::printf("MON-006: a 1 kHz sine with one polarity clipped to a quarter, and inverted\n");
    samples clipped = sine(1000, monitor::rate);
    for (std::int16_t& sample : clipped) {
        sample = sample > 0 ? sample : static_cast<std::int16_t>(-((-sample + 3) / 4)); // Python's s // 4
    }
    long sum = 0;
    for (int i = 0; i < 48; ++i) {
        sum += clipped[static_cast<std::size_t>(i)];
    }
    const long mean = sum >= 0 ? sum / 48 : -((-sum + 47) / 48);
    samples one;
    samples other;
    for (const std::int16_t sample : clipped) {
        one.push_back(static_cast<std::int16_t>(sample - mean));
        other.push_back(static_cast<std::int16_t>(mean - sample));
    }
    show("  difference", std::abs(readings(one).back() - readings(other).back()), 0, 50);
}

} // namespace

int main() {
    fingerprint();
    the_scale_and_low_levels();
    bursts();
    the_return();
    across_frequency();
    beside_a_locked_frequency();
    a_constant_offset();
    either_polarity();
    return failures == 0 ? 0 : 1;
}
