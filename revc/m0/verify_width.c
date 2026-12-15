// Check each commanded width separately. The source word is a report
// of the controller's decision. The three captures come from other pins.
typedef struct {
    unsigned period,phase,valid,width[3];
    unsigned short wire[8];
    unsigned received,status;
} PulseSnapshot;

typedef struct {
    unsigned bad;
    int discrepancy;
} PulseVerdict;

typedef struct {
    unsigned short table[256];
    unsigned context;
} WatchSetup;

void verify_pulse(const PulseSnapshot* s,PulseVerdict* result,const WatchSetup* setup) {
    result->bad=1;
    result->discrepancy=0;
    if(s->valid!=7 || s->period<3733 || s->period>4001 || s->received!=7 || s->status)return;
    const unsigned short* x=s->wire;
    unsigned seq=(unsigned)x[0]|((unsigned)x[1]<<16);
    if(seq!=s->phase || (x[5]>>12)!=10u) {result->bad=4;return;}
    unsigned crc=setup->context;
    for(unsigned k=0;k<6;++k) {
        unsigned y=x[k];
        crc=((crc&255u)<<8)^setup->table[(crc>>8)^(y&255u)];
        crc=((crc&255u)<<8)^setup->table[(crc^y)>>8];
    }
    if(crc!=x[6]) {result->bad=8;return;}
    unsigned a=x[2]&4095u,b=(x[2]>>12)|((x[3]&255u)<<4);
    if(a-1u>=4094u || b-1u>=4094u) {result->bad=16;return;}
    unsigned target[3];
    target[0]=(x[3]>>8)|((x[4]&15u)<<8);
    target[1]=x[4]>>4;
    target[2]=x[5]&4095u;
    int worst=0;
    unsigned reason=0;
    for(unsigned k=0;k<3;k++) {
        if(target[k]<224u || target[k]>2576u || !s->width[k] || s->width[k]>=1335u) {
            result->bad=32;return;
        }
        int actual=8400*(int)s->width[k];
        int expected=(2790-(int)target[k])*(int)s->period;
        int error=actual>expected?actual-expected:expected-actual;
        if(error>worst)worst=error;
        if(error>23100)reason|=64u<<k;
    }
    result->discrepancy=worst;
    result->bad=reason;
}
