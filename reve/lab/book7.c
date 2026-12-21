#define EP_CLOCK_480
#define EP_BOOK
#include "short_case.h"
void entry(const EPlan *p,const ESWord *x,ESBody *s,ESAnswer *r) {
    es_step(p,x,s,r);
}
