#pragma once
#include "motor.hpp"
#include <cstdio>
#include <array>
#include <cmath>
#include <stdexcept>

#ifndef EXCHANGE_TICKS
#define EXCHANGE_TICKS 36
#endif

namespace bench {
// Mixed-step coupling. The circuit predictor supplies the time integral
// of winding volts. The independent flux and mechanics solver advances
// its own states and replaces the predictor before the next observations.
// Binary protocol on local pipes only. No state is read by the controller.
struct Coupled : Hook {
    static constexpr double interval=EXCHANGE_TICKS/36.e6;
    std::array<double,17> packet{};
    unsigned count=0;
    void exchange(drive::Motor* x,const double* loads,double dt) override {
        packet[0]+=dt;
        for(int k=0;k<2;k++) {
            int j=1+8*k;
            auto v=x[k].winding_v;
            packet[j]+=v[0]*dt;
            packet[j+1]+=(v[1]-v[2])*(dt/drive::root3);
            packet[j+2]+=loads[k]*dt;
        }
        if(packet[0]<interval-2.e-14) return;
        if(packet[0]>interval+2.e-14) throw std::runtime_error("missed exchange deadline");
        for(int k=0;k<2;k++) {
            int j=1+8*k;
            // Only the first three values are model inputs. The remaining
            // values are for scoring, never for resetting the flux solver.
            packet[j]/=packet[0]; packet[j+1]/=packet[0]; packet[j+2]/=packet[0];
            for(int n=0;n<3;n++) packet[j+3+n]=x[k].i[n];
            packet[j+6]=x[k].joint.q;
            packet[j+7]=x[k].joint.w;
        }
        if(std::fwrite(packet.data(),sizeof(double),packet.size(),stdout)!=packet.size() ||
           std::fflush(stdout)) throw std::runtime_error("exchange writer");
        std::array<double,10> reply;
        if(std::fread(reply.data(),sizeof(double),reply.size(),stdin)!=reply.size())
            throw std::runtime_error("missing co-simulation response");
        for(double v:reply) if(!std::isfinite(v)) throw std::runtime_error("bad co-simulation response");
        for(int k=0;k<2;k++) {
            for(int n=0;n<3;n++) x[k].i[n]=reply[5*k+n];
            x[k].joint.q=reply[5*k+3]; x[k].joint.w=reply[5*k+4];
        }
        ++count; packet.fill(0.);
    }
    void finish() const {
        if(!count || packet[0]!=0.) throw std::runtime_error("incomplete co-simulation");
    }
};
} // namespace bench
