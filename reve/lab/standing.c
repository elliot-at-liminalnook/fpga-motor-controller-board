/* Compare the C receiver to an independent time and identity oracle. */
#include "../controller/standing.h"
#include <stddef.h>
unsigned standing(const EGIdentity *id,uint64_t mark,unsigned startup,const EGTour *events,
                  EGVerdict *out,unsigned n,unsigned bytes) {
    if(!events || !out || !id || !n || bytes!=sizeof(EGTour)+sizeof(EGIdentity)+sizeof(EGVerdict))
        return UINT32_MAX;
    EGState s;
    eg_init(&s,id,mark,startup);
    for(unsigned i=0;i<n;i++)eg_cycle(&s,events+i,out+i);
    return s.refused;
}
