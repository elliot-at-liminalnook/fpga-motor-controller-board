#pragma once
#include <stdint.h>
/* Sensor records only. There is deliberately no operation to clear a fault,
   validate hardware, renew motion or change a limit. One owner per channel. */
enum { EV_BIND=1,EV_CLOCK=2,EV_SEQUENCE=4,EV_CONTENT=8,EV_AGE=16,EV_COMPLETE=32 };
typedef struct {
    uint64_t when;                      /* expected physical centroid in local us */
    uint32_t binding,kind,next,period;  /* non-reused installation, 1..4, us */
    uint32_t earliest,latest,fault,pad;
} EVStream;
typedef struct {
    uint64_t now,event;                 /* local receive decision, observed aperture */
    uint32_t qualified,count;
    uint8_t data[32];
} EVFrame;
typedef struct {
    uint32_t fault,age;
    int32_t value[4];
} EVSample;

static inline uint32_t ev_word(const uint8_t *p) {
    return p[0] | (uint32_t)p[1]<<8 | (uint32_t)p[2]<<16 | (uint32_t)p[3]<<24;
}
static inline uint32_t ev_crc(const uint8_t *p) {
    /* Standard reflected CRC-32/ISO-HDLC. Accidental corruption only. */
    static const uint32_t table[16]={
      0x00000000u,0x1db71064u,0x3b6e20c8u,0x26d930acu,
      0x76dc4190u,0x6b6b51f4u,0x4db26158u,0x5005713cu,
      0xedb88320u,0xf00f9344u,0xd6d6a3e8u,0xcb61b38cu,
      0x9b64c2b0u,0x86d3d2d4u,0xa00ae278u,0xbdbdf21cu};
    uint32_t a=0xffffffffu;
    for(unsigned j=0;j<28;j++) {
        a^=p[j];
        a=(a>>4)^table[a&15u];
        a=(a>>4)^table[a&15u];
    }
    return ~a;
}
static inline int32_t ev_signed(const uint8_t *p) {
    uint32_t q=p[0] | (uint32_t)p[1]<<8 | (uint32_t)p[2]<<16;
    return (int32_t)(q^0x800000u)-8388608;
}
static inline unsigned ev_sync(uint64_t a,uint64_t b) {
    return a>b ? a-b<=2u : b-a<=2u;
}
static inline unsigned ev_check(const EVStream *s,const EVFrame *x) {
    if(s->fault)return s->fault;
    if(!s->binding||!s->when||s->kind<1||s->kind>4||s->pad||
        (s->period!=125u&&s->period!=250u&&s->period!=500u)||
        s->earliest<1u||s->latest<s->earliest||s->latest>2000u||
        s->latest-s->earliest+5u>=s->period||
        !s->next||s->next==0xffffffffu||s->when+s->period<s->when)return EV_BIND;
    if(!x||x->count!=32)return EV_COMPLETE;
    if(x->qualified!=1u||!ev_sync(x->event,s->when))return EV_CLOCK;
    if(x->now<x->event||x->now-x->event<s->earliest||
        x->now-x->event>s->latest)return EV_AGE;
    const uint8_t *b=x->data;
    if(ev_crc(b)!=ev_word(b+28)||b[0]!=0xe5u||b[2]!=1||b[3]!=0)return EV_CONTENT;
    if(b[1]!=s->kind||ev_word(b+4)!=s->binding)return EV_BIND;
    if(ev_word(b+8)!=s->next)return EV_SEQUENCE;
    uint32_t d=ev_word(b+12)-(uint32_t)x->event;
    if(d>2u&&0u-d>2u)return EV_CLOCK;
    return 0;
}
/* The receiving scheduler must also call this independently of incoming data.
   At the final permitted tick, process a waiting word first. */
static inline unsigned ev_watch(EVStream *s,uint64_t now) {
    if(!s)return EV_BIND;
    if(!s->fault && now>s->when && now-s->when>s->latest+2u)s->fault=EV_COMPLETE;
    return s->fault;
}
static inline unsigned ev_take(EVStream *s,const EVFrame *x,EVSample *y) {
    if(!y) {
        if(s&&!s->fault)s->fault=EV_BIND;
        return EV_BIND;
    }
    y->age=0;
    for(unsigned k=0;k<4;k++)y->value[k]=0;
    if(!s)return y->fault=EV_BIND;
    s->fault=ev_check(s,x);
    y->fault=s->fault;
    if(!s->fault) {
        y->age=(uint32_t)(x->now-x->event);
        for(unsigned k=0;k<4;k++)y->value[k]=ev_signed(x->data+16+3*k);
        ++s->next;
        s->when+=s->period;
    }
    return y->fault;
}
