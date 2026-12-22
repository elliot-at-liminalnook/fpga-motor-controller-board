#ifndef REVE_FALL_H
#define REVE_FALL_H
/* Recorder diagnostic only. No permission/torque outputs. A fresh, externally
   qualified stationary hold is required for every new event. 1 kHz, age 1 ms. */
#include <math.h>
typedef struct {
    unsigned number,age,valid,stationary_setup,alarm,averaged;
    float shear_N;
} EShear;
typedef struct {
    unsigned next,mode,working,fault,n;
    float buffer[48],reference,previous,integral,velocity,travel;
} EFall;
typedef struct {
    unsigned ready,fast,guarded;
    float speed_mms,um,forecast_mms,forecast_um,lower,upper;
} EDescent;
enum { EF_SEQUENCE=1, EF_INVALID=2, EF_ORIGIN=3, EF_STOP=4 };
static inline unsigned efail(EFall *s,unsigned code){
    if(!s->fault)s->fault=code;
    return s->fault;
}
static inline int eflegal(float x){return x>=-7.64f && x<=7.64f;}
static inline float efstep(EFall *s,float reading){
    float force=s->mode ? reading : .5f*(reading+s->previous);
    s->previous=reading;
    float acceleration=9.80665f*(force/s->reference-1.f);
    s->integral+=force;
    s->travel+=s->velocity+.5f*acceleration;
    s->velocity+=acceleration;
    s->n++;
    return acceleration;
}
static inline unsigned efall(EFall *s,const EShear *x,EDescent *out){
    if(out)*out=(EDescent){0};
    if(!s || !out)return s?efail(s,EF_INVALID):EF_INVALID;
    if(s->fault)return s->fault;
    if(!x || x->stationary_setup!=1u || x->valid!=1u || x->age!=1u ||
       x->alarm>1u || x->averaged>1u || !eflegal(x->shear_N))
        return efail(s,EF_INVALID);
    if(x->number!=s->next || x->number>=0xfffffff0u ||
       (s->next && x->averaged!=s->mode))return efail(s,EF_SEQUENCE);
    s->mode=x->averaged;
    unsigned k=s->next++;
    if(!x->alarm){
        if(s->working)return efail(s,EF_STOP);
        s->buffer[k%48u]=x->shear_N;
        return 0;
    }
    if(!s->working){
        if(k<48u || s->n)return efail(s,EF_ORIGIN);
        float weight=0.f;
        for(unsigned d=1;d<=48u;d++){
            float f=s->buffer[(k-d)%48u];
            if(!eflegal(f))return efail(s,EF_INVALID);
            if(d>=9u)weight+=f;
        }
        s->reference=.025f*weight;
        if(!(s->reference>=.4f && s->reference<=4.8f))return efail(s,EF_ORIGIN);
        for(unsigned d=9;d<=48u;d++){
            if(fabsf(s->buffer[(k-d)%48u]-s->reference)>.080f)
                return efail(s,EF_ORIGIN);
        }
        s->working=1u;
        s->previous=s->buffer[(k-9u)%48u];
        for(unsigned d=8u;d>0u;d--)efstep(s,s->buffer[(k-d)%48u]);
    }
    if(s->n>=48u)return efail(s,EF_STOP);
    if(!(s->reference>=.4f && s->reference<=4.8f &&
         eflegal(s->previous) && fabsf(s->integral)<400.f &&
         fabsf(s->velocity)<12000.f && fabsf(s->travel)<600000.f))return efail(s,EF_INVALID);
    float a=efstep(s,x->shear_N),n=(float)s->n;
    float err=.003f*n+.035f*sqrtf(n);
    float lo=s->integral-err,hi=s->integral+err;
    out->lower=9.80665f*(lo/(s->reference+(lo>0.f?.008f:-.008f))-n)-1.f;
    out->upper=9.80665f*(hi/(s->reference+(hi>0.f?-.008f:.008f))-n)+1.f;
    out->speed_mms=s->velocity;
    out->um=s->travel;
    out->forecast_mms=s->velocity+a;
    out->forecast_um=s->travel+s->velocity+.5f*a;
    out->fast=out->speed_mms< -15.f;
    out->guarded=out->upper< -15.f;
    out->ready=1u;
    return 0;
}
#endif
