#pragma once
#include <stdint.h>

/* Planar balance option at 2 kHz. Effort is per wheel. A separate
   authority must validate the sensor configuration, the current limit
   and every tick of operation. Outputs cannot open a physical enable. */
enum { EB_GYRO,EB_GRAVITY,EB_WHEEL,EB_OFFSET };
enum { EB_CLOCK=1,EB_HEALTH=2,EB_DENY=4,EB_PROFILE=8,EB_TILT=16,EB_PITCH_RATE=32 };
typedef struct {
    float kp[4];                 /* A per m, rad, m/s, rad/s */
    float pole,smooth,lp,lever,radius,per_count,ceiling;
    unsigned estimator;
} EBProfile;
typedef struct {
    uint32_t tick,imu_us,encoder_us;
    unsigned valid,authorized;
    int32_t counts;              /* unwrapped displacement since a stationary datum */
    float gyro,forward;          /* rad/s, specific force m/s² along body x */
} EBRead;
typedef struct {
    uint32_t tick,stamp;
    unsigned fault;
    float datum,pitch,position,speed,vel,history,accel,offset;
} EBState;
typedef struct { float request,raw;unsigned status; } EBOutput;

static inline int eb_inside(float a,float high){return a>=-high && a<=high;}
static inline unsigned eb_reject(EBState *s,EBOutput *out,unsigned err) {
    if(s)s->fault|=err;
    if(out){out->request=0;out->raw=0;out->status=s?s->fault:err;}
    return s?s->fault:err;
}
static inline unsigned eb_loop(const EBProfile *p,const EBRead *u,EBState *s,EBOutput *out) {
    if(!p || !u || !s || !out)return eb_reject(s,out,EB_PROFILE);
    if(s->fault)return eb_reject(s,out,s->fault);
    if(s->tick!=u->tick || s->tick>=8000000u)return eb_reject(s,out,EB_CLOCK);
    if(u->authorized!=1u)return eb_reject(s,out,EB_DENY);
    if(!s->tick) {
        if(p->estimator>EB_OFFSET || !(p->radius>.01f && p->radius<.5f) ||
           !(p->ceiling>0.f && p->ceiling<=10.f) ||
           !(p->pole>=0.f && p->pole<=20.f && p->lp>0.f && p->lp<=1.f &&
             p->smooth>0.f && p->smooth<=1.f) || !eb_inside(p->lever,1.f) ||
           !(p->per_count>0.f && p->per_count<.01f) || !eb_inside(s->datum,.26f))
            return eb_reject(s,out,EB_PROFILE);
        for(int j=0;j<4;++j)if(!eb_inside(p->kp[j],2000.f))return eb_reject(s,out,EB_PROFILE);
        s->pitch=s->datum;
        s->accel=-9.80665f*s->datum;
    }
    if(u->valid!=1u || !eb_inside(u->forward,38.f) || !eb_inside(u->gyro,8.f) ||
       (uint32_t)(500u*s->tick-u->imu_us)>3500u ||
       (uint32_t)(500u*s->tick-u->encoder_us)>1500u ||
       (s->tick && (uint32_t)(u->imu_us-s->stamp)>2500u))
        return eb_reject(s,out,EB_HEALTH);
    float rate=u->gyro-s->offset;
    float travel=p->per_count*u->counts;
    float slope=2000.f*(travel-s->position);
    if(!eb_inside(slope,3.f))return eb_reject(s,out,EB_PITCH_RATE);
    s->position=travel;
    s->speed+=p->smooth*(slope+p->radius*rate-s->speed);
    float adv=slope+p->radius*rate;
    if(p->estimator==EB_OFFSET)adv+=p->lever*rate;
    float prev=s->vel;
    s->vel+=p->lp*(adv-s->vel);
    s->accel+=p->lp*(u->forward-s->accel);
    // f_body ~= a_forward + lever * pitch_acceleration - g * pitch.
    // Integrate the derivative term as a velocity difference. Never
    // differentiate an individual encoder count twice.
    const float ginv=1.f/9.80665f;
    float delta=.0005f*rate;
    if(p->estimator!=EB_GYRO) {
        float movement=p->estimator==EB_GRAVITY ? 0.f : s->vel-prev;
        delta+=p->pole*(movement*ginv-.0005f*(s->accel*ginv+s->pitch));
    }
    s->pitch+=delta;
    if(!eb_inside(s->pitch,.32f))return eb_reject(s,out,EB_TILT);
    float distance=travel+p->radius*(s->pitch-s->datum);
    float cmd=p->kp[0]*distance+p->kp[1]*s->pitch+p->kp[2]*s->speed+p->kp[3]*rate;
    if(!eb_inside(cmd,1000.f))return eb_reject(s,out,EB_PROFILE);
    out->status=0;
    out->raw=cmd;
    out->request=(cmd>p->ceiling)?p->ceiling:((cmd< -p->ceiling)?-p->ceiling:cmd);
    s->stamp=u->imu_us;
    s->tick++;
    return 0;
}
