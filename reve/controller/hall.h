/* Offline wheel experiment. Normalize a 3200 count quadrature counter
   and bound a field correction from co-latched Hall edges. No absolute
   shaft datum, authorization, gate output or physical peripheral I/O. */
#ifndef REVE_HALL_H
#define REVE_HALL_H
#include "track.h"

enum { EH_KEEP, EH_EDGES, EH_PRIOR };
enum { EH_PROFILE=1, EH_SEQUENCE=2, EH_INVALID=4, EH_JUMP=8,
       EH_ORDER=16, EH_POSITION=32, EH_LATE=64 };
typedef struct {
    int encoder_sign;
    unsigned method;
    unsigned word[6];
    float center[6],positive[6],negative[6]; /* electrical rad */
    float origin; /* independent observation aligned to first count, EH_PRIOR only */
} EHProfile;
typedef struct {
    unsigned updated,serial,micros,index,count,relative,changes,error,tracked;
    float phase,target;
} EHMemory;
typedef struct {
    unsigned valid,serial,micros,count,hall;
} EHInput;
typedef struct {
    uint16_t turn; /* fractional shaft displacement for the speed observer */
    float align;   /* independent phase origin for commutation */
} EHReading;

static inline int eh_ok(const EHProfile *p) {
    if(!p || (p->encoder_sign!=1 && p->encoder_sign!=-1) || p->method>EH_PRIOR ||
       !e_in(p->origin,-3.142f,3.142f))return 0;
    unsigned flags=0;
    float total=0.f;
    for(unsigned i=0;i<6;i++) {
        unsigned next=(i+1u)%6;
        if(!p->word[i] || p->word[i]>6u || !e_in(p->center[i],-3.142f,3.142f) ||
           !e_in(p->positive[i],-3.142f,3.142f) || !e_in(p->negative[i],-3.142f,3.142f))return 0;
        unsigned bit=p->word[i]^p->word[next];
        if(!bit || (bit&(bit-1u)))return 0;
        flags|=1u<<p->word[i];
        float width=e_wrap(p->center[next]-p->center[i]);
        float edge=e_wrap(p->positive[i]-p->negative[i]);
        if(!e_in(width,.50f,1.55f) || !e_in(edge,-.02f,.125f) ||
           !e_in(e_wrap(p->center[i]-p->negative[i]),.20f,.83f) ||
           !e_in(e_wrap(p->center[i]-p->positive[i]),.15f,.8f) ||
           !e_in(e_wrap(p->positive[next]-p->center[i]),.2f,.83f))return 0;
        total+=width;
    }
    return flags==126u && e_in(total,6.28f,6.29f);
}
static inline unsigned eh_deny(EHMemory *s,unsigned code) {
    if(!s->error)s->error=code;
    return s->error;
}
static inline unsigned eh_read(const EHProfile *p,EHMemory *s,const EHInput *x,EHReading *out) {
    out->turn=0;out->align=0.f;
    if(s->error)return s->error;
    if(!p || !x || x->valid!=1u || x->count>=3200u)return eh_deny(s,EH_INVALID);
    if(!s->updated && !eh_ok(p))return eh_deny(s,EH_PROFILE);
    unsigned k=0;
    while(k<6u && x->hall!=p->word[k])++k;
    if(k==6u)return eh_deny(s,EH_INVALID);
    int prior=s->updated!=0;
    if(!prior) {
        s->tracked=p->method==EH_PRIOR;
        s->phase=s->target=s->tracked ? p->origin : p->center[k];
        s->updated=1u;
    } else {
        if(x->micros-s->micros!=50u || x->serial!=s->serial+1u)
            return eh_deny(s,EH_SEQUENCE);
        if(s->relative>=3200 || s->index>=6 || s->count>=3200 ||
           !e_in(s->phase,-3.142f,3.142f) || !e_in(s->target,-3.142f,3.142f))
            return eh_deny(s,EH_INVALID);
        int d=(int)((x->count+4800u-s->count)%3200u)-1600;
        if(d< -2 || d>2)return eh_deny(s,EH_JUMP);
        s->relative=(unsigned)(3200+(int)s->relative+p->encoder_sign*d)%3200u;
    }
    /* One electrical count is 1.6875 degrees. Use the count lattice to
       reduce to a turn before comparing signed angles. */
    unsigned u=(s->relative*15u)%3200u;
    float rotation=((int)u-(u>=1600?3200:0))*.00196349540849f;
    if(prior && k!=s->index) {
        int forward=k==(s->index+1u)%6u;
        if(!forward && s->index!=(k+1u)%6u)return eh_deny(s,EH_ORDER);
        float edge=forward?p->positive[k]:p->negative[s->index];
        float next=e_wrap(edge-rotation);
        float gap=e_wrap(next-s->target);
        float limit=s->tracked?.105f:.7854f;
        if(!e_in(gap,-limit,limit))return eh_deny(s,EH_POSITION);
        s->tracked=1u;
        s->target=next;
        if(s->changes<65535u)s->changes++;
    }
    /* No travel in this sector beyond the candidate phase bounds. Even
       the fixed-origin comparison checks the measured edge timing. */
    float room=s->tracked?.105f:.7854f;
    float now=e_wrap(s->target+rotation);
    float distance=e_wrap(now-p->center[k]);
    if(!e_in(distance,e_wrap(p->negative[k]-p->center[k])-room,
              e_wrap(p->positive[(k+1u)%6u]-p->center[k])+room))
        return eh_deny(s,EH_LATE);
    if(p->method!=EH_KEEP) {
        float err=e_wrap(s->target-s->phase);
        const float half=.00872664626f;
        s->phase=e_wrap(s->phase+(err< -half?-half:err>half?half:err));
    }
    s->index=k;s->count=x->count;s->serial=x->serial;s->micros=x->micros;
    out->turn=(uint16_t)((s->relative*65536u+1600u)/3200u);
    out->align=s->phase;
    return 0;
}
#endif
