// Trial additional veto. Never authorises a motor. Input codes and time
// are assumed to arrive together from independent, already validated links.
// After 13.50 ms (fixture removed), compare FIRST contact on a short reach.
// Keep the two exact command checks, original current checks and hard stop.
#pragma once

struct Scale {
    int tap[6];
    int bias;
};
struct Word {
    int frame, id, torque, accel, valid;
};
struct Agreement {
    int next, samples, age, report, effect, trip, cause;
    int history[6];
    long long last;
};
enum { EFFECT_INPUT=1, EFFECT_AGE=2, EFFECT_UNEXPECTED=3, EFFECT_MISSING=4,
       EFFECT_REVERSE=5, EFFECT_RANGE=6, EFFECT_TIME=7 };

static inline int effect_fail(struct Agreement *s,int j,int cause) {
    if(!s->cause){s->cause=cause;s->trip=j;}
    return s->cause;
}

static inline void effect_start(struct Agreement *s,const struct Scale *c) {
    const struct Agreement initial={0,0,0,-1,-1,-1,0,{0},0};
    *s=initial;
    // Maximum absolute accumulator input is bounded tightly inside 64 bits.
    long long sum=0,span=0;
    for(int i=0;i<6;i++) {
        long long x=c->tap[i];
        sum+=x;span+=(x<0?-x:x);
    }
    if(sum<500000 || sum>1100000 || span>3000000 ||
       c->bias< -100000000 || c->bias>100000000)
        effect_fail(s,0,EFFECT_INPUT);
}

static inline int effect_update(struct Agreement *s,const struct Scale *c,
        int frame,const struct Word *packet,int claim,int wait) {
    if(s->cause)return s->cause;
    if(frame<0 || frame!=s->next || frame>=8000 || wait<0 || wait>10)
        return effect_fail(s,s->next,EFFECT_TIME);
    ++s->next;
    if(claim) {
        if(frame%10 || frame<270 || s->report!=-1)
            return effect_fail(s,frame,EFFECT_TIME);
        s->report=frame;
    }
    if(packet) {
        if(packet->id!=s->samples || packet->frame!=frame || packet->valid!=1)
            return effect_fail(s,frame,EFFECT_INPUT);
        if(packet->accel< -32768 || packet->accel>32767 ||
            packet->torque< -4473924 || packet->torque>4473924)
            return effect_fail(s,frame,EFFECT_RANGE);
        if((s->samples && (s->age<1 || s->age>=3)) || (!s->samples && frame>4))
            return effect_fail(s,frame,EFFECT_AGE);
        s->age=0;
        ++s->samples;
        // ADC counts in units of 1/4096. Six timestamps include the current one.
        long long torque=(long long)packet->torque*4096-c->bias;
        for(int i=5;i>0;i--)s->history[i]=s->history[i-1];
        s->history[0]=packet->accel;
        for(int i=0;i<6;i++)torque-=(long long)c->tap[i]*s->history[i];
        long long pair=torque+s->last;
        s->last=torque;
        // Two samples × 1 N × 0.16 m × 4096 / 5.587935447692871 uNm.
        if(frame>=270 && s->samples>=7 && s->effect<0) {
            if(pair>234562481LL)s->effect=frame;
            if(pair< -234562481LL)return effect_fail(s,frame,EFFECT_REVERSE);
        }
    } else if(++s->age>=(s->samples?3:5)) {
        return effect_fail(s,frame,EFFECT_AGE);
    }
    if(s->report>=0 && s->effect<0 && frame-s->report>=wait)
        return effect_fail(s,frame,EFFECT_MISSING);
    if(s->effect>=0 && s->report<0 && frame-s->effect>=wait)
        return effect_fail(s,frame,EFFECT_UNEXPECTED);
    return 0;
}
