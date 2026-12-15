// Compare the later snapshot to the accepted report. Both counters
// run continuously. The two capture registers per phase use one input.
#include "receive_pulse.h"

void edge_stage(const EdgeBank* b,CaptureDecision* out,const Anticipated* a) {
    out->bad=a->bad;
    out->largest=out->displacement=0;
    if(a->bad)return;
    if(a->sequence!=b->sequence || b->flags!=63u) {out->bad=64;return;}
    unsigned bad=0,largest=0,displacement=0;
    for(unsigned j=0;j<3;j++) {
        unsigned first=(unsigned short)(b->rise[j]-a->epoch);
        unsigned second=(unsigned short)(b->fall[j]-a->epoch);
        if(first>=second || second>=1335u) {out->bad=128;return;}
        unsigned width=(second-first)*(8400u*32u);
        unsigned center=(first+second)*(8400u*32u);
        unsigned wanted=a->expected[j];
        unsigned gap=width>wanted?width-wanted:wanted-width;
        unsigned drift=center>a->center?center-a->center:a->center-center;
        if(gap>largest)largest=gap;
        if(drift>displacement)displacement=drift;
        if(gap>23100u*32u)bad|=256u<<j;
        if(drift>32u*8400u*32u)bad|=2048u<<j;
    }
    out->bad=bad;
    out->largest=largest;
    out->displacement=displacement;
}
