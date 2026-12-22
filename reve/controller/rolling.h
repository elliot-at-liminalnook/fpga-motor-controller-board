#ifndef REVE_ROLLING_H
#define REVE_ROLLING_H
/* Diagnostic for one 3200-count, 15-pair wheel profile at 20 kHz.
   Latch only. A missing indication never grants permission to move. */
typedef struct {
    float boundary,offset,load;
    int clear;
} EWMode;
typedef struct {
    unsigned index,count;
    int sign;
    float increment,current;
} EWInput;
typedef struct {
    unsigned steps,last,reason;
    float pos,neg;
} EWState;
enum { EW_ORDER=1, EW_INPUT=2, EW_DELTA=4, EW_MOTION=8 };
static inline unsigned ew_test(EWState *s,const EWMode *p,const EWInput *x) {
    if(s->reason)return s->reason;
    if(!p || !x || !(p->boundary>.03f && p->boundary<=.35f &&
            p->offset>=0.f && p->offset<.003f && p->load>=0.f && p->load<.001f) ||
            (p->clear!=0 && p->clear!=1) || (x->sign!=1 && x->sign!=-1) ||
            x->count>=3200u || !(x->increment>=-2.f && x->increment<=2.f) ||
            !(x->current>=-20.f && x->current<=20.f))
        return s->reason=EW_INPUT;
    if(x->index!=s->steps || s->steps>=0xfffffffeu)return s->reason=EW_ORDER;
    int move=s->steps?(int)((x->count+4800u-s->last)%3200u)-1600:0;
    if(move < -2 || move>2)return s->reason=EW_DELTA;
    s->steps++;s->last=x->count;
    if((p->clear && move) || x->index<4u){
        s->pos=0.f;s->neg=0.f;
        return 0;
    }
    float residual=x->increment-(float)(x->sign*move)*.02945243113f;
    float allowed=p->offset+p->load*(x->current>=0.f?x->current:-x->current);
    float a=s->pos+residual-allowed;
    float b=s->neg-residual-allowed;
    /* Check both values before saturation to preserve unordered faults. */
    if(!(a<=p->boundary && b<=p->boundary))return s->reason=EW_MOTION;
    s->pos=a<0.f?0.f:a;s->neg=b<0.f?0.f:b;
    return 0;
}
#endif
