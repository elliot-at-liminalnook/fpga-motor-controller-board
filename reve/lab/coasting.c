#include "../controller/recover.h"
unsigned e_trial_braking(ERecover *state,const EBrakePlan *cfg,const EBrakeInput *q,
                         uint32_t step,uint32_t trend,int32_t *out) {
    if(!state)return 0;
    if(step)return er_brake(state,cfg,q,step,trend,out);
    return eb_reduce(&state->base,cfg,q,out);
}
