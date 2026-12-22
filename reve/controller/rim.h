#ifndef REVE_RIM_H
#define REVE_RIM_H
/* Only for synchronized, polarity-normalized wheel inputs at 20 kHz.
   Native count units are 3 (one of 3200). A slotted rim transition
   is 25 (one of 384). Never authorize a move or restore drive here. */
typedef struct {
    unsigned tick,valid,count,beams;
} ERimRead;

typedef struct {
    unsigned step,last,code,error;
    int positive,negative;
} ERim;

enum { ER_NO_DATA=1, ER_SEQUENCE=2, ER_COUNT=4, ER_CODE=8, ER_DISTANCE=16, ER_CORRUPT=32 };
static inline unsigned er_test(ERim *s,const ERimRead *x){
    if(!s)return ER_CORRUPT;
    if(s->error)return s->error;
    if(!x || x->valid!=1u || x->count>=3200u || x->beams>=4u)return s->error=ER_NO_DATA;
    if(x->tick!=s->step || s->step>=0xfffffffeu)return s->error=ER_SEQUENCE;
    if(s->last>=3200u || s->code>=4u || s->positive<0 || s->negative<0 ||
       s->positive>44 || s->negative>44 || s->positive+s->negative>44)
        return s->error=ER_CORRUPT;
    unsigned phase=x->beams^(x->beams>>1);
    if(s->step){
        int delta=(int)x->count-(int)s->last;
        if(delta>1600)delta-=3200;
        if(delta< -1600)delta+=3200;
        if(delta>2 || delta< -2)return s->error=ER_COUNT;
        unsigned move=(phase-s->code)&3u;
        if(move==2u)return s->error=ER_CODE;
        int change=3*delta-(move==1u?25:move==3u?-25:0);
        int hi=s->positive+change,lo=s->negative-change;
        if(hi>44 || lo>44)return s->error=ER_DISTANCE;
        s->positive=hi>0?hi:0;
        s->negative=lo>0?lo:0;
    }
    s->step++;
    s->last=x->count;
    s->code=phase;
    return 0;
}
#endif
