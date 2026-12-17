// Copyright 2026 Timothy Place

package MonitorMetadata {
    doc /*
     * What a part of the model carries for tools/check_model.py to hold against the tree. A path
     * is relative to the repository's root.
     */
    private import ScalarValues::*;

    metadata def Owns {
        doc /* The files a part owns. Each file under example/include/ and example/src/ is owned
             * by exactly one part. */
        attribute paths : String[1..*];
    }
    metadata def Planned {
        doc /* A part none of whose files is written yet. The mark goes when the first is. */
    }
}

package Monitor {
    doc /*
     * The signal level monitor's architecture: its four parts and the part that joins them, the
     * three threads, what passes between the parts, which part may use which, and which
     * requirements each part answers. The numbers and the wording are the requirements'
     * (example/requirements/monitor.sdoc); how a part works is its detailed design's.
     */
    private import ScalarValues::*;
    private import MonitorMetadata::*;
    private import MonitorRequirements::*;

    item def Block {
        doc /* 48 frames of one channel, each a 16-bit sample, as the interrupt hands them over. */
    }
    item def Samples {
        doc /* Samples of one channel in the measuring thread, in the arithmetic the filter and
             * the meter share. */
    }
    item def Reading {
        doc /* A level in hundredths of a dB, with the count of blocks dropped since reset. */
    }

    port def BlockPort {
        out item block : Block;
    }
    port def SamplePort {
        out item samples : Samples;
    }
    port def ReadingPort {
        out item reading : Reading;
    }

    part def Thread {
        doc /* One thread of execution: a call site that runs at its own pace. */
    }

    part def BlockQueue {
        doc /* A ring of 8 blocks between one thread that pushes and one that pops. Neither
             * waits: a push into a full ring drops the block and counts it. It knows nothing of
             * audio. */
        @Planned;
        @Owns { paths = "example/include/monitor/block_queue.h"; }
        port pushed : ~BlockPort;
        port popped : BlockPort;
    }

    part def HighPass {
        doc /* The filter ahead of the meter: flat from 31.5 Hz up, falling below 12 Hz, so a
             * constant offset is not measured. */
        @Planned;
        @Owns { paths = "example/include/monitor/high_pass.h"; }
        port input : ~SamplePort;
        port output : SamplePort;
    }

    part def Meter {
        doc /* The quasi-peak detector with the standard's attack and return, and the scale that
             * turns its level into a reading at the end of a period. It defines Reading. */
        @Planned;
        @Owns { paths = ("example/include/monitor/meter.h", "example/include/monitor/reading.h"); }
        port input : ~SamplePort;
        port output : ReadingPort;
    }

    part def Mailbox {
        doc /* One value from one thread to one other, the newest winning and neither waiting.
             * It knows nothing of what the value is. */
        @Planned;
        @Owns { paths = "example/include/monitor/mailbox.h"; }
        port posted : ~ReadingPort;
        port taken : ReadingPort;
    }

    part def LevelMonitor {
        doc /* The monitor as its user holds it: the four parts joined, and the three calls, one
             * for each thread. It is the only part that knows of the others. */
        @Planned;
        @Owns { paths = "example/include/monitor/monitor.h"; }

        part queue : BlockQueue;
        part highPass : HighPass;
        part meter : Meter;
        part mailbox : Mailbox;

        part interrupt : Thread {
            doc /* Hands a block to the queue, 1,000 times a second. */
        }
        part measuring : Thread {
            doc /* Pops blocks, filters and measures them, and posts a reading each period. */
        }
        part reader : Thread {
            doc /* Takes the newest reading at its own pace. */
        }

        connect queue.popped to highPass.input;
        connect highPass.output to meter.input;
        connect meter.output to mailbox.posted;

        message handOver of Block from interrupt to queue;
        message pop of Block from measuring to queue;
        message post of Reading from measuring to mailbox;
        message take of Reading from reader to mailbox;

        satisfy 'MON-001' by meter;
        satisfy 'MON-002' by meter;
        satisfy 'MON-003' by meter;
        satisfy 'MON-004' by highPass;
        satisfy 'MON-005' by highPass;
        satisfy 'MON-006' by meter;
        satisfy 'MON-007' by meter;
        satisfy 'MON-008' by mailbox;
        satisfy 'MON-009' by queue;
        satisfy 'MON-011' by queue;
        satisfy 'MON-012' by meter;
        satisfy 'MON-013' by highPass;
        satisfy 'MON-013' by meter;
        satisfy 'MON-014' by meter;
    }

    dependency from LevelMonitor to BlockQueue;
    dependency from LevelMonitor to HighPass;
    dependency from LevelMonitor to Meter;
    dependency from LevelMonitor to Mailbox;

    part monitor : LevelMonitor;
    satisfy 'MON-008' by monitor;
    satisfy 'MON-010' by monitor;
}
