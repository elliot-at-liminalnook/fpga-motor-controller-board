#ifndef REVE_RECOVER_H
#define REVE_RECOVER_H
#include "coasting.h"

/* Limit recovery of an explicitly optional braking request. An independent
   cutoff still has full priority. Caller must withdraw on any zero status.
   The forecast uses only two already received local samples. */
typedef struct {
    EBrakeLog base;
    uint32_t step,lead,prev_mV;
} ERecover;
static inline unsigned er_brake(ERecover *m,const EBrakePlan *plan,
               const EBrakeInput *input,uint32_t step,uint32_t lead,
               int32_t *result) {
    if(result)*result=0;
    if(!m)return 0;
    if(!plan || plan->rule!=2 || !input || !result || !step || step>10000u ||
       lead>1u || (m->base.seq && (m->step!=step || m->lead!=lead ||
          m->prev_mV<8000u || m->prev_mV>58000u))) {
        m->base.blocked=1u;
        return 0;
    }
    EBrakeInput actual=*input;
    uint32_t before=m->base.seq?m->base.keep:10000u;
    if(lead && m->base.seq && actual.voltage_mV>m->prev_mV &&
       actual.voltage_mV<=58000u) {
        uint32_t rise=actual.voltage_mV-m->prev_mV;
        actual.voltage_mV+=rise>1000u?1000u:rise;
        if(actual.voltage_mV>58000u)actual.voltage_mV=58000u;
    }
    if(!eb_reduce(&m->base,plan,&actual,result))return 0;
    if(m->base.keep>before+step) {
        m->base.keep=before+step;
        *result=(input->requested_mA*(int32_t)m->base.keep)/10000;
        if(*result!=input->requested_mA)m->base.loss=1u;
    }
    m->step=step;m->lead=lead;m->prev_mV=input->voltage_mV;
    return 1;
}
#endif
