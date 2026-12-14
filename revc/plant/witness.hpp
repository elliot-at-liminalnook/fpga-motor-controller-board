#pragma once
#include "range.hpp"
#include <cmath>

namespace bench {
// A separate ADC looks at physical phase currents. Its input range is
// +/-1.25 times the selected control span, 12 bits including sign.
// Filtering and sampling align to the average primary measurement.
struct WitnessSensor {
    int n=12,stride=150,first=0,next=0,count=0;
    double tau=500.,gain=1.,offset=0.,span=80.,old[6]{},value[6]{},k=0.;
    int sum[6]{};
    unsigned char serial=0;
    bool crossed=false;
    void prepare(Lab& x,const Range& p,int samples,double lag,double gain_error,
                 double bias,int mask,bool kcl) {
        if(!(samples>=1 && samples<=36 && ticks_per_period%samples==0 && lag>0. && lag<1500.
             && gain_error>0 && mask>=0 && mask<=7)) throw std::logic_error("witness setup");
        n=samples; stride=ticks_per_period/n;
        span=p.span; tau=lag; gain=gain_error; offset=bias;
        k=-std::expm1(-ns_per_tick/tau);
        first=(ticks_per_period+667-900+stride/2+int(std::lround(tau/ns_per_tick)))%ticks_per_period;
        x.m.witness_mask=mask;x.m.witness_sum=kcl;
        x.m.witness_word[0]=x.m.witness_word[1]=x.m.witness_word[2]=0;
        x.m.witness_id=0;
        // The stopped preamble assumes a known zero with a fresh frame.
        x.m.witness_valid=3;
    }
    int quantize(double i) const {
        return std::clamp(int(std::lround((i*gain+offset)*2048./(1.25*span))),-2048,2047);
    }
    void update(Lab& x,bool lost,bool stale,bool frozen,bool shared,double shared_gain) {
        int at=x.m.epoch;
        for(int i=0;i<6;i++) {
            double end=x.phase[i];
            value[i]+=(old[i]-value[i])*k+(end-old[i])*(1.-k*tau/ns_per_tick);
            old[i]=end;
        }
        if(at==first) {
            crossed=true;count=0;next=at;
            for(auto& a:sum) a=0;
        }
        if(!crossed || at!=next || count>=n) return;
        for(int i=0;i<6;i++)
            sum[i]+=quantize(value[i]*(shared && i<3?shared_gain:1.));
        next=(next+stride)%ticks_per_period;
        if(++count!=n) return;
        for(int i=0;i<6;i++) {
            if(frozen && i<3) continue;
            // Each raw count is 1.25*32768/2048 = 20 signed word units.
            int q=int(std::lround(20.*sum[i]/n));
            if(std::abs(q)>32767) q=std::clamp(q,-32767,32767);
            unsigned shift=(i%2)*16;
            auto& pair=x.m.witness_word[i/2];
            pair=(pair&~(65535u<<shift))|(unsigned(uint16_t(q))<<shift);
        }
        ++serial;
        x.m.witness_id=(unsigned(serial)<<8)|(stale?unsigned(x.m.witness_id&255):serial);
        x.m.witness_valid=lost?2:3;
    }
};
}
