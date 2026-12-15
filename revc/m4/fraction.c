// Candidate current step for a bank of three 60 kHz pulses per update.
// The build adds the extra fields to a private copy of the reference core.
// A stop or a rejected count must leave the whole sequence unusable.
#include "step.c"

void current_step(const Settings *s,const Measurements *in,History *h,Result *out) {
    core_step(s,in,h,out);
    if(s->half!=1400u || !(s->lead>=0.f && s->lead<=1.5f) ||
       (s->format!=0u && s->format!=1u && s->format!=3u))
        h->fault|=128u;
    if(h->fault==0u) {
        if(s->format==0u) {
            for(unsigned j=0;j<3;j++) {
                unsigned w=out->pulse[j];
                if(w<ticks_min || w>ticks_max || h->carry.mode!=0u)h->fault|=128u;
                for(unsigned i=0;i<3;i++)out->sequence.width[i][j]=w;
            }
        } else {
            float phase[3]={out->vu,out->vv,out->vw};
            unsigned count[3];
            for(unsigned j=0;j<3;j++) {
                float u=phase[j]*(1400.f*ticks_unit);
                // Permit only small floating point rounding at the two guard
                // boundaries. Never carry an out-of-range value into a write.
                if(!(u>=ticks_min*ticks_unit-1.f && u<=ticks_max*ticks_unit+1.f)) {
                    h->fault|=128u;
                    u=0.f;
                }
                unsigned q=(unsigned)(u+.5f);
                count[j]=q<ticks_min*ticks_unit ? ticks_min*ticks_unit :
                         q>ticks_max*ticks_unit ? ticks_max*ticks_unit : q;
            }
            if(!voltage_counts(&h->carry,h->fault==0u,s->format,count,&out->sequence))
                h->fault|=128u;
            for(unsigned j=0;j<3;j++)out->pulse[j]=out->sequence.width[0][j];
        }
    }
    if(h->fault) {
        h->carry.mode=0;
        h->prior_request=0.f;
        for(unsigned j=0;j<3;j++) {
            h->carry.remainder[j]=0;
            out->pulse[j]=0;
            for(unsigned i=0;i<3;i++)out->sequence.width[i][j]=0;
        }
        out->stop=h->fault;
    }
}
