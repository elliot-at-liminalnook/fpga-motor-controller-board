#include "../controller/transition.h"

unsigned request_tick(EShapeState *s,const EShapeRequest *q,int32_t *out) {
    return es_reference(s,q,out);
}

int shape(unsigned n,unsigned slope,int limit,const int32_t *target,int32_t *result) {
    EShapeState s={0};
    if(n>200000u || limit<1 || limit>60000)return -1;
    for(unsigned k=0;k<n;k++) {
        uint64_t us=500u+50u*k;
        EShapeRequest q={us,us+50u,k+1u,1u,slope,-limit,limit,target[k]};
        if(!es_reference(&s,&q,&result[k]))return -2;
    }
    return 0;
}
