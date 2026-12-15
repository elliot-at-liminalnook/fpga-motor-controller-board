// Proposed independent receiver. It sees six captured edges from three
// logic outputs plus a local epoch and measured update interval. The only
// signal analyzed is pulse width. It cannot certify transistor conduction.
typedef struct {
    unsigned period,phase,valid,width[3];
} PulseSnapshot;

typedef struct {
    unsigned bad;
    int discrepancy;
} PulseVerdict;

void verify_pulse(const PulseSnapshot* s,PulseVerdict* result) {
    result->bad=1;
    result->discrepancy=0;
    if(s->valid!=7 || s->period<3733 || s->period>4001 || s->phase>15)return;
    unsigned a=s->width[0],b=s->width[1],c=s->width[2];
    if(!a || !b || !c || a>=1335 || b>=1335 || c>=1335)return;
    unsigned lo=a<b?a:b,hi=a>b?a:b;
    lo=c<lo?c:lo;
    hi=c>hi?c:hi;
    // Width sum for the first low pulse on the two extreme phases.
    // The period covers three carriers, including one blank on each
    // low pulse. The four expected sums in 168 MHz ticks are
    // 2816, 2792, 2768 and 2744. The receiver clock is independent.
    int state=(int)(0xe72d8d24u>>(2u*s->phase))&3;
    int expected=2816-24*state;
    int gap=8400*(int)(lo+hi)-expected*(int)s->period;
    result->discrepancy=gap;
    result->bad=gap>37800 || gap< -37800 ? 2u:0u;
}
