#include "../controller/gather.h"
void entry(const ECorrection *cal,const EGData *x,unsigned *sticky,EGTotal *total) {
    *sticky|=eg_add(cal,x,total);
}
