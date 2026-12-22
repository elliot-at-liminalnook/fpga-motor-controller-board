#ifndef REVE_INSPECT_H
#define REVE_INSPECT_H

/* Independent software reading of two 12-byte records.
   Observe and report. Never widen permissions or drive an output.
   Inputs are completed receive buffers, not raw ADC data or live DMA.
   The history must start cleared. Treat loss of state as a restart. */
#include <stdint.h>
typedef struct { uint8_t rem[256]; } EIProfile;
typedef struct { uint8_t a[12],b[12]; } EIPair;
typedef struct {
    uint16_t slot,turn[64],error[64];
    uint8_t write,valid;
} EIHistory;

static inline int ei_read(const uint8_t *src) {
    return (int)src[0]*256+src[1];
}
static inline int ei_signed(const uint8_t *src) {
    int raw=ei_read(src);
    return raw-((raw&32768)*2);
}
static inline int ei_bad(int x) { return x< -24564 || x>24552; }
static inline unsigned ei_dist(int x) {
    unsigned count=(unsigned)x&65535u;
    return count>32768u?65536u-count:count;
}
static inline unsigned ei_watch(const EIProfile *p,const EIPair *pair,EIHistory *s) {
    const uint8_t *a=pair->a,*b=pair->b;
    unsigned ra=90u,rb=165u;
    for(unsigned i=0;i<12u;i++) {
        ra=p->rem[ra^a[i]];
        rb=p->rem[rb^b[i]];
    }
    unsigned id=s->slot;
    int bad=ra || rb || ei_read(a)!=(int)id || ei_read(b)!=(int)id ||
           (a[10]&240)!=160 || (b[10]&254)!=80;
    int angle=ei_read(a+2),delta=angle-ei_read(b+2);
    int u=ei_signed(a+4),v=ei_signed(a+6),w=ei_signed(a+8);
    int x=ei_signed(b+4),y=ei_signed(b+6),ref=ei_read(b+8);
    if(s->write>=64 || s->valid>48)return 2048u;
    unsigned q=s->write,r=s->valid;
    unsigned i=r<12?0:(q+52)&63u;
    unsigned j=r<48?0:(q+16)&63u;
    int zero=u+v+w;
    /* Branchless bit setting where possible. More than one alarm may fire. */
    unsigned z=0;
    if((a[10]&1) || ei_bad(u) || ei_bad(v) || ei_bad(w))z|=1;
    if(zero< -72 || zero>72)z|=2;
    if(u-x< -144 || u-x>144 || v-y< -144 || v-y>144)z|=4;
    if((b[10]&1) || ei_bad(x) || ei_bad(y))z|=8;
    if(r) {
        if(ei_dist(delta-s->error[i])>1536)z|=16;
        if(ei_dist(delta-s->error[j])>1536)z|=32;
        if((a[10]&2) && ei_dist(angle-s->turn[i])>640)z|=512;
    }
    if(ei_dist(delta)>4608)z|=64;
    if(a[10]&4)z|=128;
    if(a[10]&8)z|=256;
    if(ref<3055 || ref>3151)z|=1024;
    if(bad)z|=2048;
    s->slot=(uint16_t)(id+1u);
    s->turn[q]=(uint16_t)angle;s->error[q]=(uint16_t)delta;
    if(r<48)s->valid=(uint8_t)(r+1);
    s->write=(uint8_t)((q+1u)&63u);
    return z;
}
#endif
