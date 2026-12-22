#pragma once
#include "rotary.hpp"
// Dynamometer commands are imposed kinematics. Only ordinary encoder packets,
// demand and measured voltage enter the controller. Record the true fault index.
extern "C" int loaded_run(const rotary::Buffers *inputs,int n,const double *imposed,int width,
                          double *measured,int fields,double *other,int cols,int *failure) {
    try {
        if(!inputs || n<1 || n>100000 || width!=6 || fields*sizeof(double)!=sizeof(bench::Record)
               || cols!=8 || !failure || !imposed || !measured || !other)return -1;
        rotary::Axis experiment(*inputs);
        *failure=0;
        for(int i=0;i<n;++i){
            auto v=imposed+width*i;
            auto a=experiment.next(v[0],v[1],v[2],v[3],v[4],v[5]);
            if(experiment.fault){
                *failure=int(experiment.fault);
                return i;
            }
            std::memcpy(measured+i*fields,&a,sizeof(a));
            auto w=other+i*cols;
            auto &z=experiment.pulse->state.sent;
            w[0]=z.current.x;
            w[1]=z.current.y;
            auto &motor=experiment.system->core.bridge.winding;
            auto f=experiment.rotor.at(experiment.rotor.initial+v[0]+rotation::tick*
                    (v[1]+.5*rotation::tick*v[2]),v[1]+rotation::tick*v[2]);
            auto phase=motor.currents(f);
            for(int j=0;j<3;j++)w[2+j]=phase[j];
            w[5]=motor.state.real();
            w[6]=motor.state.imag();
            w[7]=motor.field();
        }
        return n;
    } catch(const std::exception &ex) {
        std::fprintf(stderr,"load experiment: %s\n",ex.what());
        return -2;
    }
}
