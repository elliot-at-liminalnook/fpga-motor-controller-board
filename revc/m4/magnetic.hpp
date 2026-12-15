#pragma once
#include "sampled.hpp"

// Use three magnetic readings for control and two independent resistive
// readings to check it. The slower shelf state precedes sampling. It has
// no access to the requested current or any future measurement.
struct Magnetic : Joined {
    using Joined::Joined;
    double slow[3]={},time_constant=0.,shelf=0.;
    double peak_error=0.,shock=0.,width=0.;
    unsigned disturbed=0;
    void prepared(Circuit& c) override {
        Joined::prepared(c);
        double first,second,khz,mv,ns;
        require(bool(std::cin>>first>>second>>khz>>shelf>>mv>>ns) &&
                first>0. && second>0. && khz>0. && ns>0. &&
                sense.mode==0 && sense.secondary>0.,"magnetic response");
        time_constant=1./(tau*1000.*khz);
        shock=mv*.001*.66/sense.sensitivity;
        width=ns*1.e-9;
        for(auto& channel:sense.channel)
            channel.model.setup(0.,c.motor.p.shunt_R,first*1.e-9,second*1.e-9);
        // The backup now uses the amplifier with the 1 us output hold.
        for(auto& ch:sense.backup)ch.prepare(1,1.e-6,3.e-6);
    }
    void motion(Circuit& c,double dt) override {
        double prior[3];
        for(unsigned j=0;j<3;++j)prior[j]=sense.channel[j].model.y;
        Joined::motion(c,dt);
        if(dt<=1.e-15)return;
        double gain=-std::expm1(-dt/time_constant);
        for(unsigned j=0;j<3;++j) {
            double end=sense.channel[j].model.y;
            slow[j]+=(prior[j]-slow[j])*gain+
                   (end-prior[j])*(1.-gain*time_constant/dt);
        }
    }
    void convert(Circuit& c,unsigned k) override {
        // Apply RF feedthrough at the readout without changing filter
        // states. A phase edge can perturb both U and V independently.
        double old[3];
        for(unsigned j=0;j<3;++j) {
            auto& ch=sense.channel[j];
            old[j]=ch.model.y;
            double age=sense.time-ch.previous;
            require(age>=-1.e-13,"noncausal interference");
            double disturbance=0.;
            if(age<8.*width && shock!=0.) {
                disturbance=std::copysign(std::abs(shock),ch.voltage-.5*c.voltage)*
                            std::exp(-age/width)*(shock<0. ? -1.:1.);
                ++disturbed;
                peak_error=std::max(peak_error,std::abs(disturbance));
            }
            ch.model.y+=shelf*(old[j]-slow[j])+disturbance;
            ch.peak=std::max(ch.peak,std::abs(ch.model.y));
        }
        Joined::convert(c,k);
        for(unsigned j=0;j<3;++j)sense.channel[j].model.y=old[j];
    }
    void audit(const Circuit& c) const {
        sense.audit(c);
        unsigned inside=0,suppressed=0,total=0;
        double held=0.;
        for(auto& ch:sense.backup) {
            inside+=ch.inside;
            suppressed+=ch.suppressed;
            held=std::max(held,ch.max_step);
            total+=ch.captured;
        }
        std::cout<<c.name<<" "<<inside<<" "<<suppressed<<" "<<total<<" "
                 <<held<<" "<<peak_error<<" "<<disturbed<<"\n";
    }
};
