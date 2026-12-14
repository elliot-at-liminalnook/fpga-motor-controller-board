#pragma once
#include "lab.hpp"
#include <istream>
#include <stdexcept>

// C simulation fixtures. Units at the motor remain SI. The held
// converter and control interface use one signed fraction of span.
namespace bench {
struct Range {
    double v,R,L_uH,kt,gear,eff,J,shunt,wire,limit,span,probe_ratio,offset,noise;
    double drop,nF,ron,prop;
    int kp,ki,ten,refine,delay;
    void read(std::istream& s) {
        if(!(s>>v>>R>>L_uH>>kt>>gear>>eff>>J>>shunt>>wire>>limit>>span
             >>probe_ratio>>offset>>noise>>drop>>nF>>ron>>prop>>kp>>ki>>ten>>refine>>delay))
            throw std::logic_error("profile");
        if(!(v>0. && R>0 && L_uH>0 && kt>0 && J>0 && (gear==10 || gear==8) &&
             eff>0 && eff<=1 && shunt>0. && wire>=0. && span>limit && limit>0 &&
             probe_ratio>0 && noise>=0 && drop>=0 && nF>0 && ron>0 && prop>=0 &&
             kp>0 && kp<=32767 && ki>0 && ki<=32767 && (ten==0 || ten==1) &&
             refine>0 && refine<=16 && delay>=0 && delay<=1000))
            throw std::logic_error("invalid drive profile");
    }
    double physical(double normalized) const { return normalized*span/80.; }
    double word(double A) const { return A*80./span; }
    void init(Lab& x,drive::Spec::Mode mode=drive::Spec::FREE) const {
        x.vbus=v; x.substeps=refine;
        x.m.trial_limit=amp_word(word(limit)); x.m.trial_gear_ten=ten;
        x.m.trial_kp=kp; x.m.trial_ki=ki;
        x.noise=word(noise);
        x.pcb.shaped=true;
        x.offset_A[0]=x.offset_A[3]=word(offset);
        for(auto& g:x.gain) g=shunt/.0005*probe_ratio;
        for(auto& m:x.motor) {
            m.p.mode=mode; m.p.wire_R=wire; m.p.L=L_uH*1.e-6; m.p.R=R;
            m.p.diode_V=drop; m.p.pole_C=nF*1.e-9; m.p.switch_R=ron;
            m.p.shunt_R=shunt; m.p.Kt=kt; m.p.gear=gear;
            m.p.efficiency=eff; m.p.inertia=J;
        }
        auto& o=x.bridge.opt;
        o.tau_ns=0.; o.driver_ns=prop;
        o.turn_on_scale=0.; o.turn_off_scale=0.;
        x.count_delay=delay*(ticks_us/2);
    }
};

// Separate fixture cap for reduced ranges. The original phase-fault
// contacts and the original digital stop conditions retain their veto.
struct FixtureTrip {
    int held[6]{};
    bool stop[2]{};
    int onset=-1;
    void update(Lab& x,const Range& p) {
        for(unsigned i=0;i<6;i++) {
            if(std::abs(x.phase[i])>=.9*p.span) ++held[i];
            else held[i]=0;
            if(held[i]>=12) {
                stop[i/3]=true;
                if(onset<0) onset=int(x.now)-1;
            }
        }
        if(stop[0]) x.pcb.A_PH_OK=false;
        if(stop[1]) x.pcb.B_PH_OK=false;
    }
};
}
