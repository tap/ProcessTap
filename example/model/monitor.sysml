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
    item def Sample {
        doc /* One 16-bit sample of a block, as the measuring thread unpacks it. */
    }
    item def Filtered {
        doc /* The high-pass's output for one sample: 32 bits, the sample times 4096 with its
             * mean removed. */
    }
    item def Level {
        doc /* A level in hundredths of a dB, once a period. */
    }
    item def Count {
        doc /* The blocks dropped since reset. */
    }
    item def Reading {
        doc /* A level with the count of blocks dropped since reset. */
    }

    port def BlockPort {
        out item block : Block;
    }
    port def SamplePort {
        out item sample : Sample;
    }
    port def FilteredPort {
        out item filtered : Filtered;
    }
    port def LevelPort {
        out item level : Level;
    }
    port def CountPort {
        out item count : Count;
    }
    port def ReadingPort {
        out item reading : Reading;
    }

    part def Thread {
        doc /* One thread of execution: a call site that runs at its own pace. */
    }

    part def BlockQueue {
        doc /* A ring between one thread that pushes and one that pops; its size is the
             * monitor's to choose. Neither waits: a push into a full ring drops the value and
             * counts it, and any thread may read the count. It knows nothing of audio. */
        @Owns { paths = "example/include/monitor/block_queue.h"; }
        port pushed : ~BlockPort;
        port popped : BlockPort;
        port dropped : CountPort;
    }

    part def HighPass {
        doc /* The filter ahead of the meter: flat from 31.5 Hz up, falling below 12 Hz, so a
             * constant offset is not measured. */
        @Owns { paths = "example/include/monitor/high_pass.h"; }
        port input : ~SamplePort;
        port output : FilteredPort;
    }

    part def Meter {
        doc /* The quasi-peak detector with the standard's attack and return, and the scale that
             * gives its level at the end of a period, which it counts. Its files define Reading;
             * it does not build one. */
        @Owns { paths = ("example/include/monitor/meter.h", "example/include/monitor/reading.h"); }
        port input : ~FilteredPort;
        port output : LevelPort;
    }

    part def Mailbox {
        doc /* One value from one thread to one other, the newest winning and neither waiting.
             * It knows nothing of what the value is. */
        @Owns { paths = "example/include/monitor/mailbox.h"; }
        port posted : ~ReadingPort;
        port taken : ReadingPort;
    }

    part def LevelMonitor {
        doc /* The monitor as its user holds it: the four parts joined, the three calls, one for
             * each thread, and reset(), before the interrupt is enabled. It is the only part that
             * knows of the others, and what is its own is on the measuring thread: it sets the
             * ring at 8 blocks, unpacks each block into samples, and builds each Reading from the
             * meter's level and the queue's count. */
        @Owns { paths = "example/include/monitor/monitor.h"; }

        part queue : BlockQueue;
        part highPass : HighPass;
        part meter : Meter;
        part mailbox : Mailbox;

        part interrupt : Thread {
            doc /* Hands a block to the queue, 1,000 times a second. */
        }
        part measuring : Thread {
            doc /* Pops blocks, runs each sample through the filter and the meter, and posts a
                 * reading each period. */
        }
        part reader : Thread {
            doc /* Takes the newest reading at its own pace. */
        }

        connect highPass.output to meter.input;

        /* A message runs the way its payload moves, from the part that had it to the thread
         * that calls for it, or back. */
        message handOver of Block from interrupt to queue;
        message pop of Block from queue to measuring;
        message sample of Sample from measuring to highPass;
        message level of Level from meter to measuring;
        message count of Count from queue to measuring {
            doc /* Written by the interrupt's push and read here: the one word outside the ring
                 * and the mailbox that crosses threads. */
        }
        message post of Reading from measuring to mailbox;
        message take of Reading from mailbox to reader;

        satisfy 'MON-001' by meter;
        satisfy 'MON-002' by meter;
        satisfy 'MON-003' by meter;
        satisfy 'MON-004' by highPass;
        satisfy 'MON-005' by highPass;
        satisfy 'MON-005' by meter;
        satisfy 'MON-006' by meter;
        satisfy 'MON-007' by meter;
        satisfy 'MON-008' by meter;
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
    satisfy 'MON-011' by monitor;
}
