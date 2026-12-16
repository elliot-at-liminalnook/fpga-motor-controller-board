#pragma once
#include <array>
#include "direction.hpp"
#include "../../plant/loadcell.hpp"

namespace stylus {
// Two detectors on opposite sides of a moving, opaque vane share one emitter.
// Optical coefficients describe the virtual hardware. The estimator receives
// only quantized intensities and the instrument's calibration observations.
struct Divider {
    int kind=0;
    double zero=0.,sum_low=0.,sum_high=0.;
    std::array<double,9> sensor{},newtons{};
    void load(std::istream& in) {
        if(!(in>>kind>>zero>>sum_low>>sum_high) || kind<0 || kind>1 ||
           !(sum_high>sum_low && sum_low>0.))throw std::invalid_argument("calibration");
        for(int i=0;i<9;i++) {
            if(!(in>>sensor[i]>>newtons[i]) || !std::isfinite(sensor[i]) ||
                 !std::isfinite(newtons[i]) || (i && (!(sensor[i]>sensor[i-1]) ||
                 !(newtons[i]>newtons[i-1]))))throw std::invalid_argument("pressure knots");
        }
    }
    double measure(double a,double b,bool& fault) const {
        if(a<=0. || (kind && (b<=0. || a+b<sum_low || a+b>sum_high))) {
            fault=true;
            return 0.;
        }
        double v=(kind?std::log(a/b):a)-zero;
        int r=1;
        while(r<8 && sensor[r]<v)++r;
        double w=(v-sensor[r-1])/(sensor[r]-sensor[r-1]);
        return newtons[r-1]+w*(newtons[r]-newtons[r-1]);
    }
};

struct Light {
    double spacing=0.,width=0.,datum=0.,slide=0.;
    double spread[2]={},intensity[2]={},scatter[2]={},background[2]={};
    double rise=0.,fall=0.,flicker=0.,gain_change=0.,noise=0.,adc=0.,end=0.;
    double start=0.,step=0.;
    double fast[2]={};
    bool cold=true;
    strain::Channel random{};
    void read(std::istream& in) {
        if(!(in>>spacing>>width>>datum>>slide>>rise>>fall>>flicker>>gain_change>>noise>>adc>>end
                >>start>>step>>random.seed) ||
           !(spacing>0. && width>0. && rise>0. && fall>0. && adc>0. && noise>=0. &&
             random.seed && end>0. && flicker>=0. && flicker<=.95))
            throw std::invalid_argument("light source");
        for(int k=0;k<2;k++) {
            if(!(in>>spread[k]>>intensity[k]>>scatter[k]>>background[k]) ||
               !(spread[k]>0. && intensity[k]>=0. && scatter[k]>=0. &&
                 scatter[k]<=1. && background[k]>=0.))
                throw std::invalid_argument("detector");
        }
    }
    static double distribution(double edge,double sigma) {
        return 1./(1.+std::exp(cap(-edge/sigma,32.)));
    }
    void step_time(double x,double time,double dt) {
        double phase=std::min(1.,time/end);
        double gain=std::max(0.,1.+gain_change*phase+
              flicker*std::sin(2.*3.14159265358979323846*120.*time));
        if(time>=start)gain*=step;
        for(int j=0;j<2;j++) {
            double rel=x-datum+phase*slide+(j?-.5:.5)*spacing;
            double unblocked=distribution(rel-.5*width,spread[j])+
                             distribution(-rel-.5*width,spread[j]);
            double v=background[j]+intensity[j]*gain*(scatter[j]+(1.-scatter[j])*unblocked);
            if(cold)fast[j]=v;
            else fast[j]+=-std::expm1(-2.1972245773362196*dt/(v>fast[j]?rise:fall))*(v-fast[j]);
        }
        cold=false;
    }
    double reading(int j,bool& fault) {
        double v=fast[j]+noise*random.random();
        if(v>=1.8)fault=true;
        return std::clamp(quantize(v,adc),0.,1.8);
    }
};
} // namespace stylus
