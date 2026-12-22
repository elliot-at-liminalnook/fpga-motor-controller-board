#pragma once
/* Withhold newly requested torque while a contact has only one witness.
   Executed on completed measurement events. A veto is latched.
   This stage has no way to restore it. All units below are motor microamps. */
#include <stdint.h>

enum {ER_FULL,ER_HOLD,ER_ZERO,ER_HALF,ER_TAPER};
enum {ER_TIMING=1,ER_LIMIT=2,ER_STALE=4,ER_DENIED=8,ER_LATCH=16,ER_MODE=32};
typedef struct {
    uint32_t next;
    unsigned cause,mode,open,age;
    int32_t previous[2],anchor[2];
} ERState;
typedef struct {
    int32_t issue[2];
    unsigned veto,provisional;
} ERAction;

static inline unsigned er_numerator(unsigned mode,unsigned age) {
    switch(mode) {
        case ER_HOLD:return 10u;
        case ER_HALF:return 5u;
        case ER_TAPER:return age<10u ? 10u-age : 0u;
        default:return 0u;
    }
}
static inline int32_t er_reduce(int32_t previous,unsigned mode,unsigned age) {
    /* Divide first, preserving truncation toward zero in both directions. */
    const int32_t fraction=(int32_t)er_numerator(mode,age);
    return previous/10*fraction+(previous%10)*fraction/10;
}

static inline unsigned er_step(ERState *s,uint32_t tick,unsigned mode,int32_t a,int32_t b,
                  unsigned awaiting,unsigned valid,unsigned hard_stop,ERAction *out) {
    if(!out)return ER_DENIED;
    out->issue[0]=out->issue[1]=0;
    out->veto=ER_DENIED;
    out->provisional=0u;
    if(!s)return out->veto;
    if(s->cause)return out->veto=s->cause;
    if(tick!=s->next || tick>=UINT32_MAX-1u)s->cause|=ER_TIMING;
    if(mode>ER_TAPER || (tick && s->mode!=mode))s->cause|=ER_MODE;
    if(a< -60000000 || a>60000000 || b< -30000000 || b>30000000)s->cause|=ER_LIMIT;
    if(valid!=1u || awaiting>1u)s->cause|=ER_STALE;
    if(hard_stop)s->cause|=ER_LATCH;
    if(s->cause)return out->veto=s->cause;
    if(awaiting) {
        if(!s->open) {
            s->anchor[0]=s->previous[0];
            s->anchor[1]=s->previous[1];
            s->open=1u;s->age=0;
        }
        if(s->age>=10u)return out->veto=s->cause=ER_DENIED;
        s->age++;
        out->provisional=s->age;
    } else {
        s->open=0;s->age=0;
    }
    s->mode=mode;
    s->next++;
    out->issue[0]=a;out->issue[1]=b;
    if(s->open && mode!=ER_FULL)
        for(unsigned k=0;k<2;k++)out->issue[k]=er_reduce(s->anchor[k],mode,s->age);
    s->previous[0]=out->issue[0];s->previous[1]=out->issue[1];
    return out->veto=0u;
}
