#include "../controller/observation.h"
_Static_assert(sizeof(EVStream)==40,"stream layout");
_Static_assert(sizeof(EVFrame)==56,"wire layout");
_Static_assert(sizeof(EVSample)==24,"result layout");

void entry(const unsigned *which,const EVFrame *x,EVStream *s,EVSample *y) {
    (void)which;
    ev_take(s,x,y);
}
