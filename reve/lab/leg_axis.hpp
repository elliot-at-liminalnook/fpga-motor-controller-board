#pragma once
#include "rotary.hpp"
#include "landing.hpp"
#include "../controller/stance.h"

namespace land {
using rotation::tick;
using rotary::need;
struct Settings {
    double mass,gain,rate,damping,ceiling,continuous,threshold,target,duration;
    double history,step,zero,slope,known_age,latency,drop,cut,stuck,sag_time,sag,bus;
};
struct Result {
    double body,foot,compression,body_rate,foot_rate,rotor_rate,
      reaction,ground,contact,peak_load,peak_body,measured,rate,alarm,requested,issued,
      torque,push,current,peak,limit,voltage,link,copper,square,shaft,offset,mechanical,
      energy,work,drag,heat,external,magnetic,incident;
};
enum Reason { MEASUREMENT=1,CURRENT=2,STROKE=3,PRESSURE=4,LINK=5,INVALID=6 };

inline int simulate(const rotary::Buffers& motor,const Rig &r,const Settings &s,const double *noise,
                 int length,double *dest,int *event,double *final) {
    Physical model(r);
    rotary::Axis electric(motor);
    EFootPlan plan{float(s.mass),float(s.rate),float(s.damping),float(s.gain),
                   float(s.ceiling),float(s.continuous),float(s.threshold),
                   float(s.target),unsigned(s.duration)};
    int delay=int(s.history),pipeline=int(s.latency);
    need(s.bus>10. && s.bus<=54. && s.step>0. && delay>=0 && delay<=1000
            && pipeline>=0 && pipeline<=1000 && s.sag>=0. && s.bus-s.sag>5.,
            "landing program");
    std::vector<double> location(length+1),command(length);
    double act=0.,force=0.,prior=0.,last=0.,volts=s.bus,seen=0.,initial_touch=0.;
    int steps=int(r.substeps);
    EFoot state{};
    auto stop=[&](int count,int why,int code){
        event[0]=why;event[1]=code;
        final[0]=model.energy();final[1]=model.initial;
        return count;
    };
    for(int i=0;i<length;i++) {
        const auto &x=model.x;
        if(i==int(s.cut))return stop(i,LINK,0);
        // Sensor captures at a specified position in the local history.
        // A stale value that lies about its age is a distinct injection.
        location[i]=x.displacement();
        if(i%10==0){
            if(i<int(s.stuck) || s.stuck<0.){
                double read=location[std::max(0,i-delay)];
                seen=std::round((read*s.slope+s.zero+noise[i/10])/s.step)*s.step;
            }
            EFootSample packet{unsigned(i/10),unsigned(s.known_age),unsigned(i!=int(s.drop)),
                               1u,float(seen)};
            if(el_update(&state,&plan,&packet))return stop(i,MEASUREMENT,int(state.fault));
            act=state.amps;
        }
        command[i]=act;
        force=i>=pipeline?command[i-pipeline]:0.;
        double speed=-x.speed()*r.transform(),position=-x.displacement()*r.transform();
        double accel=(speed-prior)/tick;
        prior=speed;
        double supply=i>=int(s.sag_time) && s.sag_time>=0.?s.bus-s.sag:s.bus;
        auto data=electric.next(position,speed,accel*electric.rotor.scale,force,supply,volts);
        if(electric.fault)return stop(i,CURRENT,int(electric.fault));
        volts=supply;
        double poke=i>=20.*r.load_ms && i<20.*r.load_end?r.body_load:0.;
        double peak_body=-1.e7,peak_ground=0.,impulse=0.;
        for(int k=0;k<steps;k++){
            model.next(data.torque,poke,tick/steps);
            peak_body=std::max(peak_body,model.reaction);
            peak_ground=std::max(peak_ground,model.force);
            impulse+=model.force/steps;
        }
        if(peak_ground>0. && !initial_touch)initial_touch=(i+1)*tick;
        double energy=model.work-last;
        last=model.work;
        Result rec{x.body,x.foot,x.displacement(),x.up,x.down,speed,model.reaction,impulse,
           initial_touch,peak_ground,peak_body,seen,state.speed,double(state.alarm),act,force,
           data.torque,data.torque*r.transform(),data.q,data.peak,data.limited,supply,data.net_W,
           data.dissipated_W,data.rms_sum,data.shaft_W,energy-data.shaft_W*tick,model.balance,
           model.energy(),model.work,model.drag_loss,model.ground_loss,model.external,data.field_W,
           data.balance};
        std::memcpy(dest+i*sizeof(rec)/sizeof(double),&rec,sizeof(rec));
        if(data.peak>72.)return stop(i+1,PRESSURE,0);
        if(!std::isfinite(x.speed()))return stop(i+1,INVALID,0);
        if(x.displacement()>.065 || x.displacement()<-.005)return stop(i+1,STROKE,0);
    }
    return stop(length,0,0);
}
}

extern "C" int leg_landing(const rotary::Buffers *motor,const double *rig,int count,
                 const double *cfg,int dimension,const double *noise,int n,
                 double *waves,int fields,int *events,double *final) {
    try{
        if(n<=0 || n>20000 || fields*sizeof(double)!=sizeof(land::Result))return -2;
        return land::simulate(*motor,rotary::load<land::Rig>(rig,count),
            rotary::load<land::Settings>(cfg,dimension),noise,n,waves,events,final);
    }catch(const std::exception& e){
        std::fprintf(stderr,"landing problem: %s\n",e.what());return -1;
    }
}
