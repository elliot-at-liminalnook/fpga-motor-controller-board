#pragma once
// Observation substitute in a private build of the original single-axis rig.
#include "observation.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>

namespace adapter {
struct Settings {
    unsigned period{},delay{},lag{};
    // Tap tables for a conversion landing at the current tick or 25 us earlier.
    double weights[2][36]{};
};
static thread_local Settings port{};
static thread_local unsigned delivered=0;
static thread_local unsigned worst=0;
inline void put(uint8_t *p,uint32_t v,int n) {
    for(int i=0;i<n;i++)p[i]=uint8_t(v>>(8*i));
}
struct Sensor {
    double samples[64]{};
    unsigned count=0,ready=0,queued=0,release=0;
    double old=0.,older=0.;
    EVStream port_state{};
    EVFrame frame{};
    template<class Noise,class Read>
    void take(int tick,double raw,double sigma,double step,Noise &sense,Read &out) {
        constexpr uint64_t base=0x100000000ull-2300u;
        unsigned t=unsigned(tick+1)*50u;
        samples[tick%64]=raw;
        unsigned start=(t-50u)/port.period;
        unsigned next=t/port.period;
        // First deliver a pending conversion. The history below only ever
        // contains physical samples through this controller tick.
        auto drain=[&](){
            if(!queued||release>t)return;
            EVSample y{};
            if(ev_take(&port_state,&frame,&y))throw std::runtime_error("rejected sensor data");
            out.raw=y.value[0]*.000002;
            out.time_force=(frame.event-base)*1.e-6;
            out.fresh=true;
            ++delivered;
            worst=std::max(worst,unsigned(base+t-frame.event));
            queued=0;
        };
        out.fresh=false;
        drain();
        if(next>start) {
            unsigned when=next*port.period;
            auto &weights=port.weights[(t-when)/25u];
            double reading=0.;
            for(int i=0;i<36;i++)reading+=weights[i]*samples[std::max(tick-i,0)%64];
            double e=sense.unit();
            // At 2 kHz the final average of two 4 kHz conversions
            // changes the correlation. Match lag one and drop lag two.
            double colored=port.period==500u ?
                .9880690906950905*e+.154011272356854*old :
                .90361518*e+.42801688*old+.01676766*older;
            older=old;old=e;
            if(next>=3) {
                // The slow link test can queue several complete messages.
                reading=std::round((reading+sigma*colored)/step)*step;
                double units=std::round(reading/.000002);
                if(std::abs(units)>8388607.)throw std::runtime_error("force representation");
                unsigned expected=when-port.lag;
                auto &pkt=ring[count%8u];
                pkt.event=base+expected;
                pkt.now=base+when+port.delay;
                pkt.qualified=1;pkt.count=32;
                auto *p=pkt.data;
                p[0]=0xe5;p[1]=1;p[2]=1;p[3]=0;
                put(p+4,0x1222,4);put(p+8,count+1,4);put(p+12,uint32_t(pkt.event),4);
                put(p+16,uint32_t(int32_t(units)),3);
                put(p+28,ev_crc(p),4);
                unsigned age=port.lag+port.delay;
                if(!count)port_state={pkt.event,0x1222,1,1,port.period,age-5,age+5,0,0};
                ++count;
                if(count-ready>8)throw std::runtime_error("pending sensor slots");
            }
        }
        if(!queued && ready<count) {
            frame=ring[ready%8u];release=unsigned(frame.now-base);++ready;queued=1;
        }
        drain();
        // The receiver processes arrivals in hardware time. Check for
        // silence up to the last physical boundary of this service tick.
        if(count&&ev_watch(&port_state,base+t))throw std::runtime_error("sensor silence");
    }
    EVFrame ring[8]{};
};
}
extern "C" int port_config(unsigned rate,unsigned delay,unsigned lag,const double *weights) {
    if(rate&&(rate!=125&&rate!=250&&rate!=500))return 1;
    if(rate&&(lag<150||lag>800||delay>500||delay<20))return 1;
    adapter::port.period=rate;adapter::port.delay=delay;adapter::port.lag=lag;
    if(rate)for(unsigned j=0;j<2;j++)for(unsigned i=0;i<36;i++)
        adapter::port.weights[j][i]=weights[j*36+i];
    adapter::delivered=0;adapter::worst=0;
    return 0;
}
extern "C" unsigned port_count(){return adapter::delivered;}
extern "C" unsigned port_oldest(){return adapter::worst;}
