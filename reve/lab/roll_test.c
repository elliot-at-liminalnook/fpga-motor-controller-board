#include "../controller/rolling.h"
#include <stddef.h>
/* Isolated C test interface. */
unsigned roll_run(const EWInput *x,const EWMode *p,unsigned length,unsigned *issues,
                  float *positive,float *negative) {
    EWState s={0};
    for(unsigned i=0;i<length;i++) {
        issues[i]=ew_test(&s,p,x+i);
        positive[i]=s.pos;
        negative[i]=s.neg;
    }
    return s.reason;
}
