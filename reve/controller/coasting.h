#ifndef REVE_COASTING_H
#define REVE_COASTING_H
#include <stdint.h>

/* Optional, host-authorized reduction of regenerative braking. 20 kHz.
   No independent protection credit. Coasting and all intermediate efforts
   must already be allowed. An error requires withdrawal outside this code.
   The external shutdown never waits for it. Freeze settings per segment. */
typedef struct {
    uint32_t knee_mV,span_mV,rule;
    int32_t direction;
} EBrakePlan;

typedef struct {
    uint32_t seq,live,coast,valid;
    uint64_t now_us,until_us,observed_us;
    int32_t limit_mA,requested_mA;
    uint32_t voltage_mV;
    int32_t speed; /* last local rotor estimate in signed rad/s */
} EBrakeInput;

typedef struct {
    uint32_t seq,keep,loss,blocked;
    uint64_t time_us;
    EBrakePlan plan;
} EBrakeLog;

static inline unsigned eb_reduce(EBrakeLog *log,const EBrakePlan *cfg,
             const EBrakeInput *packet,int32_t *out) {
    if(out)*out=0;
    if(!log)return 0;
    if(log->blocked || !cfg || !packet || !out ||
       (cfg->direction!=1 && cfg->direction!=-1) || cfg->rule<1 || cfg->rule>3 ||
       cfg->knee_mV<43000 || cfg->knee_mV>46500 || cfg->span_mV>2000 ||
       cfg->knee_mV+cfg->span_mV>47000 || (cfg->rule!=1u && !cfg->span_mV) ||
       packet->live!=1u || packet->coast!=1u || packet->valid!=1u ||
       packet->voltage_mV<8000 || packet->voltage_mV>58000 ||
       packet->speed< -3000 || packet->speed>3000 ||
       packet->limit_mA<1 || packet->limit_mA>60000 ||
       packet->requested_mA>packet->limit_mA || packet->requested_mA< -packet->limit_mA ||
       log->seq==UINT32_MAX || packet->seq!=log->seq+1u ||
       packet->now_us>UINT64_MAX-50u || packet->observed_us>packet->now_us ||
       packet->now_us-packet->observed_us!=50u || packet->until_us<packet->now_us+50u ||
       (log->seq && (log->time_us>UINT64_MAX-50u || packet->now_us!=log->time_us+50u ||
          cfg->direction!=log->plan.direction || cfg->rule!=log->plan.rule ||
          cfg->knee_mV!=log->plan.knee_mV || cfg->span_mV!=log->plan.span_mV ||
          log->keep>10000u || log->loss>1u))) {
        log->blocked=1u;
        return 0;
    }
    int32_t value=packet->requested_mA;
    if(!log->seq) {
        log->plan=*cfg;
        log->keep=10000u;
    }
    log->time_us=packet->now_us;
    log->seq=packet->seq;
    /* Direction must agree with the recent estimate during any opposing
       request. No credit for a requested direction alone. */
    int32_t speed=cfg->direction*packet->speed;
    if(speed< -5 || (value*cfg->direction<0 && speed<5)) {
        log->blocked=1u;
        return 0;
    }
    if(value*cfg->direction<0) {
        uint32_t keep=10000u;
        if(packet->voltage_mV>=cfg->knee_mV) {
            uint32_t above=packet->voltage_mV-cfg->knee_mV;
            keep=cfg->rule==1u || above>=cfg->span_mV ?
                 0u:(cfg->span_mV-above)*10000u/cfg->span_mV;
        }
        if(cfg->rule!=2u && keep>log->keep)keep=log->keep;
        log->keep=keep;
        int32_t applied=(value*(int32_t)keep)/10000;
        if(applied!=value)log->loss=1u;
        value=applied;
    }
    *out=value;
    return 1u;
}
#endif
