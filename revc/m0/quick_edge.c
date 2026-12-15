// The monitor carries only the verdict. Keep diagnostic maxima in the
// test fixture. Unsigned differences outside [-limit,limit] either exceed
// 2*limit after biasing or wrap to the upper end of the unsigned range.
#include "receive_pulse.h"

void edge_stage(const EdgeBank* b,CaptureDecision* out,const Anticipated* a) {
    out->bad=a->bad;
    out->largest=out->displacement=0;
    if(a->bad)return;
    if(a->sequence!=b->sequence || b->flags!=63u) {out->bad=64;return;}
    unsigned bad=0;
    const unsigned lim=23100u*32u,near=32u*8400u*32u;
    for(unsigned j=0;j<3;j++) {
        unsigned first=(unsigned short)(b->rise[j]-a->epoch);
        unsigned second=(unsigned short)(b->fall[j]-a->epoch);
        if(first>=second || second>=1335u) {out->bad=128;return;}
        unsigned width=(second-first)*(8400u*32u);
        unsigned center=(first+second)*(8400u*32u);
        if(width+lim-a->expected[j]>2u*lim)bad|=256u<<j;
        if(center+near-a->center>2u*near)bad|=2048u<<j;
    }
    out->bad=bad;
}
