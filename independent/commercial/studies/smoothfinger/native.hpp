// Host-native stand-in for the pinned emulator wrappers (execute.hpp and
// collector.hpp at b4a9646). The pin runs the same C source natively and in
// an Arm emulator on every call and stops on any difference, so the native
// result is the result. The knobs below default to the pinned behaviour.
#pragma once
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <stdexcept>
#include <string>
#include <vector>
namespace knob {
inline double env(const char* k,double d){const char* s=std::getenv(k);return s?std::atof(s):d;}
// ADC_FRAC, PWM_FRAC: extra fractional bits. 0 = as pinned, 60 = continuous.
static const double adc_frac=env("ADC_FRAC",0),pwm_frac=env("PWM_FRAC",0);
static const double gauss=env("GAUSS",0);   // Gaussian noise per reading, codes RMS
static const double gain_mul=env("GAIN",1); // current-loop gain multiplier
static const double lag_mul=env("SHIFT",0); // extra sampling lead, clock ticks (multiple of 4)
static const double pwm_carry=env("CARRY",0);
static const double enc_cont=env("ENC",0);  // 1 = continuous angle into the transform
static const double range=env("RANGE",1);   // ADC full scale relative to the pin
static const double spread=env("SPREAD",0);  // 1 = pulse steps as in the pinned logic, see share()
// The logic path counts 900 steps per update and splits them over three pulses of
// 300 steps, carrying the remainder (frame_pwm, DISTRIBUTE=1). So pulses inside one
// update can differ by one step. The Arm path repeats one length three times.
inline double share(double t,unsigned j,unsigned pulses,double half){
    if(!(spread>0))return t;
    const double want=std::floor(t/half*900.+.5),steps=900./pulses;
    return (std::floor(want*(j+1)/pulses)-std::floor(want*j/pulses))*half/steps;
}
static const int wait=int(env("WAIT",0));      // whole extra updates before a new pulse length takes effect
static const double post=env("POST",0);        // Gaussian noise added after rounding, codes RMS
inline double late(int k,double x){
    static double q[3][4];static int n[3];if(wait<1)return x;
    const int w=wait<4?wait:4,i=n[k]%w;const double y=n[k]<w?x:q[k][i];q[k][i]=x;++n[k];return y;
}
inline double grid(double x,double bits){
    if(bits>=40)return x;
    const double s=std::ldexp(1.,int(bits));return std::floor(x*s+.5)/s;
}
inline double adc(double raw){                  // nearest code, clipped
    if(adc_frac>=40)return std::fmin(4095.,std::fmax(0.,raw));
    const double s=std::ldexp(1.,int(adc_frac));
    return std::fmin(4095.,std::fmax(0.,std::round(raw*s)/s));
}
struct Normal {
    uint64_t s=0x9E3779B97F4A7C15ull^uint64_t(env("SEED",1)*7919);
    double u(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*0x1p-53;}
    double operator()(){return std::sqrt(-2*std::log(u()+1e-300))*std::cos(6.283185307179586*u());}
};
static Normal normal;
static double left[3]={};
inline float pulse(int k,float want){
    if(!pwm_carry && pwm_frac==0)return float(unsigned(want+.5f)); // exactly as pinned
    if(pwm_carry){double t=want+left[k];double y=grid(t,pwm_frac);left[k]=t-y;return float(y);}
    return float(grid(want,pwm_frac));
}
}
#include "step.c"
struct Cortex {
    explicit Cortex(const char*){}
    void setup(const Settings&){}
    unsigned compare(const Settings& s,const Measurements& in,History& h,Result& r){
        r=Result{};current_step(&s,&in,&h,&r);return 1;
    }
};
