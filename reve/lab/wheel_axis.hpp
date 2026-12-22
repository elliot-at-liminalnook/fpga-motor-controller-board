#pragma once
#include "rotary.hpp"
#include "upright.hpp"

namespace pendulum {
struct Coupled {
    rotary::Axis test;
    int fault=0;
    double speed=0.,max_error=0.,work_mismatch=0.,energy=0.,link=0.,copper=0.;
    int count=0;
    double peak=0.;
    explicit Coupled(const rotary::Buffers &buf):test(buf){fault=int(test.fault);}
    double drive(const Installation& p,State x,double request,bool active,double step_s,Record& rec) {
        if(fault || !active)return 0.;
        rotary::need(std::abs(step_s-rotation::tick)<1.e-12,"carrier budget");
        double next_speed=x.relative(p.body);
        double accel=(next_speed-speed)/step_s;
        speed=next_speed;
        double position=x.shaft(p.body)+p.start;
        auto measured=test.next(position,next_speed,accel*test.rotor.scale,request,p.supply,p.supply);
        if(test.fault){fault=int(test.fault);return 0.;}
        rec.amps=measured.q;
        rec.peak=measured.peak;
        rec.bus=measured.net_W;
        rec.loss=measured.dissipated_W;
        rec.shaft=measured.shaft_W;
        rec.rms=measured.rms_sum;
        rec.clip=measured.limited/3.;
        rec.ripple=measured.instant-std::abs(measured.torque);
        max_error=std::max(max_error,std::abs(measured.balance));
        peak=std::max(peak,measured.peak);
        link+=measured.net_W*step_s;
        copper+=measured.dissipated_W*step_s;
        energy+=measured.shaft_W*step_s;
        count++;
        return measured.torque;
    }
};
}

extern "C" int drive_balance(const double* body,int cols,const double* gains,int width,
                             int n,const double* noise,double* result,int stride,
                             const rotary::Buffers* rotor,double* totals) {
    try {
        pendulum::Coupled act(*rotor);
        int size=pendulum::checked(body,cols,gains,width,n,noise,act,result,stride);
        totals[0]=act.count;totals[1]=act.max_error;totals[2]=act.peak;totals[3]=act.energy;
        totals[4]=act.link;totals[5]=act.copper;totals[6]=act.fault;
        return size;
    } catch(const std::exception& e){
        std::fprintf(stderr,"wheel problem: %s\n",e.what());
        return -9;
    }
}

// No adaptation of the drive is allowed in this open-loop cross-check.
// Feed an imposed actuator trajectory into the same feedback path.
extern "C" int drive_compare(const rotary::Buffers* buf,int n,const double* source,
            int cols,double* inspected,int width,double* block) {
    try {
        if(cols!=6 || n<=0 || width*sizeof(double)!=sizeof(bench::Record))return -1;
        rotary::Axis axis(*buf);
        for(int j=0;j<n;j++) {
            auto point=source+cols*j;
            auto record=axis.next(point[0],point[1],point[2],point[3],point[4],point[5]);
            if(axis.fault)return int(axis.fault);
            std::memcpy(inspected+j*width,&record,sizeof(record));
            auto entry=block+6*j;
            double absolute=axis.rotor.initial+point[0];
            auto truth=axis.rotor.at(absolute,point[1]);
            entry[0]=truth.speed;entry[1]=truth.x;entry[2]=truth.y;
            entry[3]=truth.A;entry[4]=truth.B;entry[5]=axis.rotor.position(absolute,0.);
        }
        return 0;
    } catch(const std::exception& ex) {
        std::fprintf(stderr,"compare: %s\n",ex.what());
        return -5;
    }
}
