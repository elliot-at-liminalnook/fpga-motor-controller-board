// Offline decoder for a proposed, padded 48-clock point-to-point read.
// The transport still has to confirm ready, fresh buffer, time and length.
// Capture at the rising edge following the edge that launched each bit.
#pragma once

typedef struct {
    unsigned first,middle,last;
} BissWords;
typedef struct {
    unsigned position,angle,warning;
} BissResult;

enum BissFault {
    BISS_HEADER=1u, BISS_CHECK=2u, BISS_ERROR=4u, BISS_TIMEOUT=8u
};

// One six-bit group. In GF(2), x^6 reduces to x+1. The bit at
// position 5 in the combined group needs one more reduction.
static inline unsigned biss_six(unsigned z) {
    z&=63u;
    return ((z^(z<<1))&63u)^((z>>5)*3u);
}

static inline unsigned biss_checksum(unsigned data) {
    unsigned crc=biss_six(data>>18);
    crc=biss_six(crc^(data>>12));
    crc=biss_six(crc^(data>>6));
    return biss_six(crc^data)^63u;
}

static inline unsigned biss_read(const BissWords* w,BissResult* v) {
    v->position=v->angle=v->warning=0u;
    // Two high bits, 13 low ACK bits and a start bit. No register
    // traffic, so require the following control bit to be zero too.
    if(w->first!=0xc001u || w->middle>0x7fffu || w->last>65535u)return BISS_HEADER;
    if(w->last&31u)return BISS_TIMEOUT;
    unsigned frame=(w->middle<<11)|(w->last>>5);
    unsigned message=frame>>6;
    if(biss_checksum(message)!=(frame&63u))return BISS_CHECK;
    if(!(message&2u))return BISS_ERROR;
    v->warning=(message&1u)^1u;
    v->position=message>>2;
    // Seven pole pairs. Round to the nearest electrical count.
    v->angle=((7u*v->position+2u)>>2)&65535u;
    return 0u;
}
