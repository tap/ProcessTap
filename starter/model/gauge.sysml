// Copyright 2026 Timothy Place

package GaugeMetadata {
    doc /* What a part carries for tools/check_model.py to hold against the tree. */
    private import ScalarValues::*;

    metadata def Owns {
        doc /* The files a part owns. Each file under include/ and src/ has exactly one owner. */
        attribute paths : String[1..*];
    }
    metadata def Planned {
        doc /* A part none of whose files is written yet. The mark goes when the first is. */
    }
}

package GaugeModel {
    doc /* The gauge's architecture: one part that scales a count, and the part that holds it. */
    private import ScalarValues::*;
    private import GaugeMetadata::*;
    private import GaugeRequirements::*;

    part def Scale {
        doc /* Turns a count into a percentage. */
        @Owns { paths = "include/gauge/scale.h"; }
    }

    part def Gauge {
        doc /* The whole: what a caller includes. */
        @Owns { paths = "include/gauge/gauge.h"; }
        part scale : Scale;
        dependency from Gauge to Scale;
        satisfy 'GAU-001' by scale;
        satisfy 'GAU-002' by scale;
    }
}
