#include "../controller/stance.h"

unsigned call_foot(EFoot *s,const EFootPlan *p,const EFootSample *x){
    return el_update(s,p,x);
}
