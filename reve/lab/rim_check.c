#include "../controller/rim.h"
unsigned compare_ring(ERim *s,const ERimRead *a,unsigned n,unsigned *codes) {
    for(unsigned i=0;i<n;i++)codes[i]=er_test(s,&a[i]);
    return s->error;
}
