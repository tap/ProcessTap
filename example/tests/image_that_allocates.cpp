// Copyright 2026 Timothy Place
//
// What the scan is for: the monitor's image with one allocation added. The build's test of
// this object must fail, which shows that the scan of monitor_image.cpp can.

#include "monitor/monitor.h"

extern "C" monitor::level_monitor* monitor_on_the_heap() {
    return new monitor::level_monitor;
}
