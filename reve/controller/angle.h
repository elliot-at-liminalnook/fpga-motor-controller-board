/* Read-only offline receiver. No peripheral access. Units are unsigned
   16-bit fractions of a turn. The count word width is not measurement accuracy.
   Accepting a record here supplies no external permission or proof of freshness. */
#ifndef REVE_ANGLE_H
#define REVE_ANGLE_H
#include <stdint.h>

enum { EA_AMT14=1, EA_AMT12, EA_OA_SIMPLE, EA_OA_FULL, EA_AS5047 };
enum { EA_GOOD=0, EA_LENGTH=1, EA_INTEGRITY=2, EA_DIAGNOSTIC=4, EA_FORMAT=8,
       EA_ORDER=16, EA_TIME=32, EA_RATE=64, EA_PORT=128, EA_MISSING=256 };

typedef struct {
    uint16_t turn, thermistor;
    uint8_t bits, temperature_present;
} EAngleWord;

typedef struct {
    unsigned valid, serial, when;
    EAngleWord last;
} EAngleHistory;

typedef struct {
    unsigned kind, serial, capture, received;
    unsigned length, bus_error;
    uint8_t data[5];
} EAngleArrival;

/* Byte framing for Rs485 is low byte first. SPI is most significant bit
   first. The SPI caller must pair the reply with the PREVIOUS request. */
static inline unsigned e_odd16(unsigned x) {
    x^=x>>8;
    x^=x>>4;
    x^=x>>2;
    x^=x>>1;
    return x&1u;
}

static inline unsigned e_angle_crc(const uint8_t *p, unsigned count) {
    unsigned c=0;
    for(unsigned n=0;n<count;++n) {
        c^=p[n];
        for(unsigned k=0;k<8;++k)c=((c<<1)^((c>>7)*7u))&255u;
    }
    return c;
}

static inline unsigned e_angle_decode(unsigned kind, const uint8_t *p,
                                       unsigned n, EAngleWord *out) {
    /* On error, clear the candidate. Every consumer must check the status. */
    out->turn=out->thermistor=0;
    out->bits=out->temperature_present=0;
    if(!p || n!=(kind==EA_OA_FULL?5u:2u))return EA_LENGTH;
    unsigned be=(unsigned)p[0]*256u+p[1], le=(unsigned)p[1]*256u+p[0];
    switch(kind) {
    case EA_AS5047:
        if(e_odd16(be))return EA_INTEGRITY;
        if(be&0x4000u)return EA_DIAGNOSTIC;
        out->turn=(uint16_t)((be&0x3fffu)*4u);
        out->bits=14;
        break;
    case EA_AMT14:
    case EA_AMT12:
    case EA_OA_SIMPLE:
        if(!e_odd16(le&0xaaaau)||!e_odd16(le&0x5555u))return EA_INTEGRITY;
        out->turn=(uint16_t)((le&0x3fffu)*4u);
        if(kind==EA_AMT12)out->turn&=0xfff0u;
        /* OA1 can transport 14 bits. Its MA702 senses 12. */
        out->bits=(uint8_t)(kind==EA_AMT14?14:12);
        break;
    case EA_OA_FULL:
        if(e_angle_crc(p,4)!=p[4])return EA_INTEGRITY;
        if(le&0x3000u)return EA_FORMAT;
        if(le&0xc000u)return EA_DIAGNOSTIC;
        out->turn=(uint16_t)(le*16u);
        out->bits=12;
        out->thermistor=(uint16_t)(p[3]*256u+p[2]);
        out->temperature_present=1;
        break;
    default:
        return EA_FORMAT;
    }
    return EA_GOOD;
}

/* One locally bound, preconfigured channel. Monotonic microsecond time
   from the host peripheral, not the time an IRQ eventually ran. Local
   serials reject lost DMA descriptors, not valid stale wire data. */
static inline unsigned e_angle_push(EAngleHistory *h, const EAngleArrival *a,
                                     unsigned kind, unsigned now, unsigned budget_us,
                                     unsigned gap_us, unsigned tolerance_q16) {
    EAngleWord word;
    if(!a)return EA_MISSING;
    if(a->kind!=kind || a->bus_error)return EA_PORT;
    unsigned failure=e_angle_decode(kind,a->data,a->length,&word);
    if(failure)return failure;
    if(!budget_us||!gap_us||budget_us>20000u||gap_us>20000u||
       !tolerance_q16||tolerance_q16>=32768u)return EA_FORMAT;
    unsigned transit=a->received-a->capture;
    if(transit>budget_us || now-a->received>budget_us-transit)return EA_TIME;
    if(h->valid) {
        unsigned dt=a->capture-h->when;
        if(a->serial!=h->serial+1u)return EA_ORDER;
        if(!dt || dt>gap_us)return EA_TIME;
        unsigned arc=((unsigned)word.turn-h->last.turn)&65535u;
        if(arc>tolerance_q16 && 65536u-arc>tolerance_q16)return EA_RATE;
    }
    h->valid=1;
    h->last=word;
    h->serial=a->serial;
    h->when=a->capture;
    return EA_GOOD;
}
#endif
