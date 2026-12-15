// Combine the offline BiSS decoder and both experimental position monitors.
// A failed transport or readout poisons the position input in this call.
// Neither a software decision nor a valid CRC proves the true shaft angle.
#pragma once
#include "curvature.h"
#include "biss.h"

typedef struct {
    BissWords words;
    unsigned reference,sequence,stamp,good;
} ReadPacket;
typedef struct {
    BissResult data;
    unsigned failure;
    AngleResult monitor;
} ReadAnswer;

static inline void read_checked(const ReadPacket* in,CurveState* history,ReadAnswer* answer) {
    answer->failure=biss_read(&in->words,&answer->data);
    AnglePacket sample={answer->data.angle,in->reference,in->sequence,in->stamp,
        answer->failure?0u:in->good,ANGLE_OTHER|ANGLE_RATE};
    curve_check(&sample,history,&answer->monitor);
}
