#pragma once
#include "rotary.hpp"
#include "shaftload.h"

// Preserve sample timing. Position at t is the most recently delivered
// observation. Effort averages 10 previously computed 50 us aperture results.
// The original bridge cannot receive motor, fixture or future analog state.
extern "C" int el_bridge(int n,const ELesson *law,const EFly *mechanism,
        const double *path,const rotary::Buffers *data,double *output) {
    try {
        if(n<1||n>4000||mechanism->inertia<=0.)return -1;
        rotary::Axis motor(*data);
        if(motor.fault)return 100+int(motor.fault);
        ELearner state{};
        EDisk disk{};
        double sensed=0.,phase=0.;
        const unsigned pairs=data->tracker->pairs;
        constexpr double dt=rotation::tick;
        constexpr double circle=2.*std::numbers::pi;
        for(int i=0;i<n;i++) {
            const double reported=sensed;
            float request=0.f;
            int stop=el_command(law,&state,unsigned(i),path+i*4,reported,&request);
            if(stop)return stop;
            double before=disk.x,start=disk.v,torque=0.,proxy=0.,q=0.,u=0.,loss=0.;
            double clipping=0.;
            for(int j=0;j<10;j++) {
                auto v=motor.next(disk.x,disk.v,disk.accel,request,
                                  mechanism->supply,mechanism->supply);
                if(motor.fault)return 100+int(motor.fault);
                if(i||j)sensed+=std::remainder(v.reported_position-phase,circle)/pairs;
                phase=v.reported_position;
                // Real throughput uses the existing C observer and measured
                // currents. This host diagnostic runs outside the PWM slots.
                EPair basis=e_xy(float(std::cos(phase)),float(std::sin(phase)));
                EPair extra=e_shape_voltage(&motor.system->core.local.field,basis);
                proxy+=law->torque_per_amp*(v.read_q*(1.+extra.x)+v.read_u*extra.y);
                q+=v.read_q;u+=v.read_u;
                el_step(mechanism,&disk,dt*(10*i+j),dt,v.torque);
                torque+=v.torque;
                clipping+=v.limited;
                disk.worst=std::max(disk.worst,v.peak);
                disk.source+=dt*v.shaft_W;
                disk.link+=dt*v.net_W;
                loss+=dt*v.dissipated_W;
                if(std::abs(disk.x)>1.05||std::abs(disk.v)>32.||
                        disk.worst>mechanism->grant_A)return 10;
            }
            el_write(output+i*LAB_FIELDS,&disk,before,start,reported,torque*.1,request,
                     proxy*.1,q*.1,u*.1,loss,reported-before,clipping);
        }
        return 0;
    }catch(...){return -2;}
}
