#include "../controller/plausible.h"
/* Compare many policies on a common measured stream without resimulating the plant. */
int first_motion(int n,const uint16_t *series,int models,const uint16_t *rules,int32_t *at) {
    if(n<1 || !series || models<1 || !rules || !at)return 1;
    for(int j=0;j<models;j++) {
        EMotionRule logic={rules[3*j],rules[3*j+1],rules[3*j+2]};
        EMotionHistory s={0};
        at[j]=-1;
        for(int i=0;i<n;i++) {
            if(em_wrong(&s,&logic,series[2*i],series[2*i+1])) {
                at[j]=i;
                break;
            }
        }
    }
    return 0;
}
