/* Causal motor observation. A sign normalizes phase order, the other
   normalizes encoder direction. Neither establishes a joint origin.
   20 kHz, one transfer per tick, timer triggers exactly 50 us apart.
   Use only a new profile and fresh history under an independent restart. */
#ifndef REVE_TRACK_H
#define REVE_TRACK_H
#include "angle.h"
#include "vector.h"

enum { ET_GRID=256, ET_DIFF=0, ET_LINEAR=1, ET_QUADRATIC=2,
       ET_MISSING=512, ET_JUMP=1024, ET_INVALID=2048, ET_WARM=4096 };
typedef struct {
    unsigned kind,pairs,transport_us,algorithm;
    int encoder_sign,phase_sign;
    float phi;                  /* Normalized electrical origin, radians */
    float delay;                /* Input delay including mean refresh, in ticks */
    float rate,max_step;        /* 1-pole, permitted consecutive raw arc radians */
    int16_t map[ET_GRID];       /* measured angle correction, rad * 2^18 */
} ETracker;
typedef struct {
    EAngleHistory input;
    unsigned count,slot,fault;
    float theta,omega,accel;    /* shaft radians and differences per tick */
    float span[20];
} ETrackState;
typedef struct {
    EPair axis;
    float shaft,turn;           /* rad at observation, electrical rad per tick */
    float residual,lead;        /* shaft tracking error, prediction in ticks */
} EEstimate;

static inline float e_wrap(float a) {
    return a>3.14159265359f ? a-6.28318530718f :
           a< -3.14159265359f ? a+6.28318530718f : a;
}
static inline EPair e_unit(float r) {
    /* Caller bounds r to +/-256 radians. Reduce to within pi/4. */
    int n=(int)(r*.636619772368f+(r>=0.f?.5f:-.5f));
    float x=(r-(float)n*1.5703125f)-(float)n*.0004838267948966192f;
    EPair c=e_rot(x);
    if(n&1)c=e_j(c);
    return n&2 ? e_scale(c,-1.f) : c;
}
static inline int e_legal_tracker(const ETracker *g) {
    return g->kind>=1 && g->kind<=5 && g->pairs>=1 && g->pairs<=63 &&
        g->transport_us>=1 && g->transport_us<=48 && g->algorithm<=ET_QUADRATIC &&
        (g->encoder_sign==-1 || g->encoder_sign==1) &&
        (g->phase_sign==-1 || g->phase_sign==1) &&
        e_in(g->phi,-3.142f,3.142f) && e_in(g->delay,-.12f,3.f) &&
        e_in(g->rate,.004f,.65f) && e_in(g->max_step,.002f,.60f);
}
static inline int e_table_valid(const ETracker *g) {
    if(!e_legal_tracker(g))return 0;
    for(unsigned n=0;n<ET_GRID;n++) {
        int difference=g->map[(n+1u)&255u]-g->map[n];
        // derivative <= 0.25. No fold or discontinuity at wrap.
        if(difference < -1608 || difference>1608)return 0;
    }
    return 1;
}
static inline float e_shaft(const ETracker *g,uint16_t code) {
    unsigned n=code>>8;
    float c=g->map[n], delta=g->map[(n+1u)&255u]-c;
    float correction=(c+(float)(code&255u)*(.00390625f)*delta)*(.000003814697265625f);
    int base=code<32768 ? (int)code : (int)code-65536;
    return e_wrap((base*.00009587379924285257f+correction)*g->encoder_sign);
}
static inline unsigned e_pause(ETrackState *s,unsigned issue) {
    if(!s->fault)s->fault=issue;
    return s->fault;
}
static inline unsigned e_track(const ETracker *g,ETrackState *s,const EAngleArrival *wire,
                               unsigned now,float back,EEstimate *out) {
    /* now is the close of the measurement aperture, back is the number
       of ticks from now to the effective center of the current samples. */
    out->axis=e_xy(0.f,0.f);
    out->shaft=out->turn=out->residual=out->lead=0.f;
    if(s->fault)return s->fault;
    if(!e_legal_tracker(g) || !e_in(back,0.f,1.f) || s->slot>=20u ||
       s->count>65535u || (!s->count && !e_table_valid(g)))
        return e_pause(s,ET_INVALID);
    if(!wire)return e_pause(s,ET_MISSING);
    if(now-wire->capture!=g->transport_us ||
       (s->input.valid && wire->capture-s->input.when!=50u))return e_pause(s,EA_TIME);
    unsigned why=e_angle_push(&s->input,wire,g->kind,now,g->transport_us,50,
                             (unsigned)(g->max_step*10430.37835f+1.f));
    if(why)return e_pause(s,why);
    float x=e_shaft(g,s->input.last.turn);
    if(s->count==0) {s->theta=x;s->omega=s->accel=0.f;}
    if(!e_in(s->theta,-3.142f,3.142f) || !e_in(s->omega,-.6f,.6f) ||
       !e_in(s->accel,-.2f,.2f))return e_pause(s,ET_INVALID);
    float advance=e_wrap(s->theta+s->omega+.5f*s->accel);
    float residual=e_wrap(x-advance);
    if(g->algorithm==ET_DIFF) {
        unsigned filled=s->count<20 ? s->count : 20;
        float old=s->span[filled<20 ? 0:s->slot];
        s->omega=filled?e_wrap(x-old)/filled:0.f;
        s->span[s->slot]=x;
        s->slot=s->slot==19u?0:s->slot+1u;
        s->theta=x;
        s->accel=0.f;
    } else {
        /* Repeated discrete observer pole 1-rate. */
        float u=g->rate, z=1.f-u;
        int quad=g->algorithm==ET_QUADRATIC;
        float a=quad?1.f-z*z*z:1.f-z*z;
        float b=quad?1.5f*u*u*(1.f+z):u*u;
        float c=quad?u*u*u:0.f;
        s->theta=e_wrap(advance+a*residual);
        s->omega+=s->accel+b*residual;
        s->accel+=c*residual;
    }
    if(s->count<65535u)s->count++;
    float lead=g->delay+(float)(now-wire->capture)*.02f-back;
    float speed=(s->omega+s->accel*lead)*g->pairs;
    float theta=e_wrap(s->theta+lead*(s->omega+.5f*lead*s->accel));
    if(!e_in(theta,-3.142f,3.142f) || !e_in(speed,-.5f,.5f))
        return e_pause(s,ET_JUMP);
    out->shaft=theta;
    out->turn=speed;
    out->residual=residual;
    out->lead=lead;
    out->axis=e_unit(theta*g->pairs+g->phi);
    return s->count>=20 ? 0u:(unsigned)ET_WARM;
}
#endif
