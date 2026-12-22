#include "../controller/reflex.h"

int scenario(unsigned n, const int32_t *actions, int32_t *observed) {
    ERState state={0};
    if(!n || n>4096 || !actions || !observed)return 1;
    for(unsigned i=0;i<n;i++) {
        ERAction result={0};
        const int32_t *a=actions+7*i;
        unsigned reason=er_step(&state,(unsigned)a[0],(unsigned)a[1],a[2],a[3],
                (unsigned)a[4],(unsigned)a[5],(unsigned)a[6],&result);
        if(reason!=result.veto)return 2;
        observed[4*i]=result.issue[0];
        observed[4*i+1]=result.issue[1];
        observed[4*i+2]=(int32_t)reason;
        observed[4*i+3]=(int32_t)result.provisional;
    }
    return 0;
}
