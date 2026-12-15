#pragma once
// A full electrical revolution is only 1/7 of a mechanical turn here.
// Keep the unscaled 4096-count mechanical word for a second comparison.
typedef struct {
    unsigned last_rotor,last_load,seen_load;
} ShaftHistory;

enum ShaftError { ROTOR_WORD=16384u, SHAFT_DIFFER=32768u, OUTPUT_JUMP=65536u };

static inline __attribute__((always_inline)) unsigned shaft_check(
        ShaftHistory *h,unsigned mode,unsigned slot,unsigned count,
        unsigned angle,unsigned output,unsigned gear,unsigned limit) {
    if(!mode)return 0u;
    unsigned fault=0u;
    if(mode>2u || count>4095u || (count*112u&65535u)!=angle ||
       output>65535u || slot>=10u || !limit || limit>8192u ||
       (gear!=12u && gear!=8u))fault|=ROTOR_WORD;
    if(slot==1u) {
        unsigned delta=(h->last_rotor*16u-output*gear+32768u)&65535u;
        unsigned error=delta>32768u?delta-32768u:32768u-delta;
        if(error*7u>limit)fault|=SHAFT_DIFFER;
        if(mode==2u && h->seen_load) {
            // 50 rad/s for 0.5 ms moves 260.76 counts. Allow an extra
            // count for rounding, and round the allowance upward.
            if(((output-h->last_load+262u)&65535u)>524u)fault|=OUTPUT_JUMP;
        }
        h->last_load=output;
        h->seen_load=1u;
    }
    h->last_rotor=count;
    return fault;
}
