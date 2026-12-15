#pragma once
// Candidate processor check on the end of a 50 us measurement window.
// start and sequence are modulo-2^32 frame numbers. subframe is a separate
// modulo-10 calendar so that counter wrap never reschedules the sensor.
enum LoadError {
    LOAD_DISAGREE=512u, LOAD_STALE=1024u, REFERENCE_CHANGED=2048u, CURRENT_STALE=4096u
};

static inline __attribute__((always_inline)) unsigned cross_check(
        unsigned sequence, unsigned source, int wanted, int actual,
        unsigned subframe, unsigned prev_angle, unsigned output, unsigned start,
        unsigned gear, unsigned tolerance) {
    unsigned stop=source!=sequence?(unsigned)CURRENT_STALE:0u;
    if(wanted!=actual)stop|=REFERENCE_CHANGED;
    if(subframe>=10u || (gear!=8u && gear!=12u) || tolerance>8192u || !tolerance)
        stop|=LOAD_STALE;
    if(subframe==1u) {
        if(sequence-start!=1u || output>65535u || prev_angle>65535u)stop|=LOAD_STALE;
        // The position word at the start of the preceding update and
        // angle captured later in that update differ by about 12.5 us.
        unsigned projected=output*gear*7u;
        unsigned delta=(prev_angle-projected+tolerance)&65535u;
        if(delta>2u*tolerance)stop|=LOAD_DISAGREE;
    }
    return stop;
}
