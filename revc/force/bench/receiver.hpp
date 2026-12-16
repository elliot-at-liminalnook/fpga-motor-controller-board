#pragma once
#include "base.hpp"
#include "../../plant/inline.hpp"

namespace touch {
// The indicated voltages are represented as equivalent phase currents.
// Integrate each channel on the switched plant's event grid. The input
// resistor and supply are outside the controller's field of view.
struct Receiver {
    const World& w;
    Noise rng;
    double elapsed=0., peak=0.;
    int during=0, outside=0;
    std::array<inline_shunt::Monitor,5> monitor{};
    std::array<double,5> gain{},zero{};
    Receiver(const World& world,Vector start)
        :w(world),rng(w.seed,0xc9c57ccbu) {
        if(!w.inline_adc)return;
        require(w.inline_adc==1. && w.switched==1. && w.pole_nf>0. &&
            w.main_tau_ns>=30. && w.spare_tau_ns>=30. &&
            w.main_lead_ns>=0. && w.spare_lead_ns>=0. &&
            w.main_pole_ns>=0. && w.spare_pole_ns>=0. &&
            w.main_zero_A>=0. && w.spare_zero_A>=0. &&
            whole(w.main_hold,0,2) && w.channel_gain>=0. && w.channel_gain<.5 &&
            w.channel_tau>=0. && w.channel_tau<.5 && w.main_noise_A>=0. &&
            w.spare_noise_A>=0. && w.adc_sd>=0., "inline current receiver");
        Noise unit(w.seed,0x8540dcb1u);
        auto phases=start.phases();
        for(int i=0;i<5;i++) {
            bool main=i<3;
            auto& m=monitor[i];
            double tau=(main ? w.main_tau_ns : w.spare_tau_ns)*(1.+2.*unit.uniform()*w.channel_tau);
            gain[i]=1.+2.*unit.uniform()*w.channel_gain;
            zero[i]=2.*unit.uniform()*(main ? w.main_zero_A : w.spare_zero_A);
            double lead=main ? w.main_lead_ns : w.spare_lead_ns;
            double pole=main ? w.main_pole_ns : w.spare_pole_ns;
            // setup only uses the ratio of the first two quantities.
            m.model.setup(lead*1.e-9,1.,pole*1.e-9,tau*1.e-9);
            m.prepare(main ? int(w.main_hold) : 0,1.e-6,3.e-6);
            m.amps=m.model.x=m.model.y=phases[i%3];
            m.voltage=w.bus;
        }
    }
    void begin() {during=outside=0;peak=0.;}
    template<class Plant>
    void advance(const Plant& p,unsigned gates,double bus,double step) {
        for(int i=0;i<5;i++) {
            int k=i%3;
            monitor[i].advance(elapsed,step,p.i[k],p.caps.v[k],bus,bool(gates&(9u<<k)));
        }
        elapsed+=step;
    }
    double code(int i,double factor,double offset) {
        bool main=i<3;
        auto& m=monitor[i];
        unsigned before=m.inside;
        double value=m.sample(elapsed);
        during+=int(m.inside-before);
        double amp=value*factor*gain[i]+offset+zero[i]+rng.unit()*(main ? w.main_noise_A : w.spare_noise_A);
        peak=max(peak,abs(amp));
        if(abs(amp)*.150>1.45)++outside;
        return 2048.+amp*(.150*4096./3.3)+rng.unit()*w.adc_sd;
    }
};
} // namespace touch
