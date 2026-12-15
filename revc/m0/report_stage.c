// Decode while the first pulse is still being captured. Keep unsigned
// timestamp differences valid across a single 32-bit counter rollover.
#include "receive_pulse.h"

void report_stage(const PulsePacket* p,Anticipated* a,const TagSetup* setup) {
    a->bad=1;
    if(p->received!=7 || p->status || p->elapsed-800u>72u)return;
    unsigned step=p->now-p->previous;
    unsigned span=p->now-p->older;
    if(step-3733u>268u || span-32u*3733u>32u*268u) {a->bad=2;return;}
    const unsigned short* v=p->word;
    unsigned sent=(unsigned)v[0]|((unsigned)v[1]<<16);
    if(sent!=p->sequence || (v[5]>>12)!=10u) {a->bad=4;return;}
    unsigned crc=setup->session;
    if(crc-1u>=65535u) {a->bad=8;return;}
    const unsigned char* bytes=(const unsigned char*)v;
    for(unsigned j=0;j<12;++j)crc=((crc&255u)<<8)^setup->table[(crc>>8)^bytes[j]];
    if(crc!=v[6]) {a->bad=8;return;}
    unsigned u=v[2]&4095u,w=(v[2]>>12)|((v[3]&255u)<<4);
    if(u-1u>=4094u || w-1u>=4094u) {a->bad=16;return;}
    unsigned target[3];
    target[0]=(v[3]>>8)|((v[4]&15u)<<8);
    target[1]=v[4]>>4;
    target[2]=v[5]&4095u;
    if(target[0]-224u>2352 || target[1]-224u>2352 ||
       target[2]-224u>2352) {a->bad=32;return;}
    for(unsigned j=0;j<3;j++)a->expected[j]=(2790u-target[j])*span;
    a->center=2810u*span;
    a->epoch=p->now;
    a->sequence=p->sequence;
    a->report_u=(int)u-2048;
    a->report_v=(int)w-2048;
    a->bad=0;
}
