#define EP_BOOK
#define EP_CLOCK_480
#include "idle_case.h"
void entry(const EPlan *p,const ESWord *x,EIStep *s,ESAnswer *r) {
    ei_step(p,x,s,r);
}
