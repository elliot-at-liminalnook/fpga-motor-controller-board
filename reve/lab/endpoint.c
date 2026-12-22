/* Compare original per-axis paths to actual full records on Cortex-M. */
#define UINT32_MAX __UINT32_MAX__
#define UINT64_MAX __UINT64_MAX__
#include "../controller/stamp.h"
#include "../controller/pace_table.h"

_Static_assert(sizeof(EGState)==80,"state ABI");
_Static_assert(sizeof(EGTour)==88,"message ABI");
_Static_assert(sizeof(EGVerdict)==24,"decision ABI");
_Static_assert(sizeof(EWState)==48,"report ABI");

void entry(const unsigned *which,const void *x,EGState *s,uint8_t *dest){
    if(*which==0u)eg_cycle(s,(const EGTour*)x,(EGVerdict*)dest);
    if(*which==1u)ew_encode(dest,48,(const EWState*)x);
    if(*which==2u)*(uint32_t*)dest=eg_message(s,(const EGTour*)x);
    if(*which==3u) {
        ERDomain *d=(ERDomain*)s;
        ERPlan p={0,0,0};
        const ERLatch *t=x;
        ERTable *page=(ERTable*)dest;
        unsigned fail=er_follow(d,t,&p);
        if(!fail)fail=er_prepare(d,&p,page);
        if(!fail)fail=er_review(page,t->epoch,p.units);
        ((uint32_t*)(dest+248))[0]=fail;
    }
}
