#pragma once
#include <array>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <stdexcept>

// Reference signal chain for a single channel per joint. A resistive
// bridge, continuous ADC, gain 128, 5 V reference, 7200 outputs/s.
// This models sensor samples and delivery, not a wired serial protocol.
namespace strain {
template<unsigned N>
struct Box {
    std::array<double,N> samples{};
    unsigned cursor=0;
    double value=0.;
    double clock(double x) {
        value+=x-samples[cursor];
        samples[cursor]=x;
        cursor=(cursor+1)%N;
        return value/N;
    }
};
struct Filter {
    std::array<Box<64>,5> first;
    Box<2> second;
    unsigned step=0,clock=0;
    static constexpr unsigned width=380;
    bool push(double x,double& out) {
        for(auto& s:first) x=s.clock(x);
        ++step;
        if(step%64==0) {
            double v=second.clock(x);
            if(step==128) {step=0;out=v;return true;}
        }
        return false;
    }
    // 921,600 modulator ticks per second, 36 MHz simulation clock.
    bool tick(double input,double& result) {
        clock+=16;
        if(clock<625) return false;
        clock-=625;
        return push(input,result);
    }
};
struct Channel {
    Filter filter;
    double sensitivity=100.; // microvolts per N m, 50 N m / 5 mV
    double range=50.,noise=.37,zero=0.,gain=1.,raw=0.,indicated=0.;
    unsigned flight=720;     // modeled data availability 20 us later
    int pending=-1;
    unsigned delivered=0;
    bool overload=false,lost=false;
    uint32_t seed=0xe0db4563u;
    // Draw independent bounded, unit-variance samples. Use after the
    // converter filter. This is not measured switching interference.
    double random() {
        double result=-6.;
        for(int i=0;i<12;i++) {
            seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
            result+=(double(seed)+.5)/4294967296.;
        }
        return result;
    }
    void prepare(double span,double nominal,double sigma,int latency=720) {
        if(!(span>0. && nominal>0. && sigma>=0. && latency>=0 && latency<5000))
            throw std::logic_error("force acquisition");
        range=span;sensitivity=nominal;noise=sigma;flight=latency;
    }
    bool tick(double moment) {
        double v=0.;
        if(filter.tick(moment,v)) {
            double input=(v*gain+zero)*sensitivity+noise*random();
            double adc_step=5.e6/128./8388608.;
            raw=std::nearbyint(input/adc_step)*adc_step/sensitivity;
            overload|=std::abs(input)>34375. || std::abs(raw)>range;
            pending=flight;
        }
        if(pending==0) {
            pending=-1;
            if(lost) return false;
            indicated=raw;++delivered;
            return true;
        }
        if(pending>0) --pending;
        return false;
    }
};
} // namespace strain
