// Offline C ABI. Three arrays cross the interface separately. Raw plant errors
// and scoring reference never enter the control calculation.
#include "dynamometer.hpp"
#include "../controller/linearize.h"
#include <cstring>
#include <limits>

namespace meter {
using namespace dyno;
constexpr int steps=2000;
constexpr int octets=4097;
constexpr int columns=12;
using Front=float[3][octets];

struct Task {
    double R,L,K,pairs,V,speed,angle;           // model
    double lead,lp,amp,hold,even,odd,decay;     // time in seconds
    double signal,noise,rho,effect;             // code in A, noise, correlated fraction, common
    double carriers,mode,N,M,delay,lag,skew;    // timings
    double kp_Hz,Rnom,Lnom,Knom,offset,werr;   // commissioning
    double expected,span,limit;                 // result calibration and policy
    double a,b;                               // approach and requested q current
    double along,across;                       // edge error in s. Opposite on U and V
    double jitter;                              // fixed per-channel gain error
    double counts;
    Case profile() const {
        Case p{};
        p.motor={R,L,K,pairs};
        p.bus=V;p.speed=speed;p.initial=angle;
        p.sensor={lead,lp,amp,hold,3.e-6,even,odd,decay};
        p.adc.full=span;
        p.adc.rail=65536;
        p.n=int(N); p.m=int(M); p.method=MOMENT;
        p.offset=delay+skew; p.scheduled=delay; p.compensate=lag;
        p.configured={Rnom,Lnom,Knom,pairs}; p.kp_hz=kp_Hz;
        p.limit=limit;p.carriers=unsigned(carriers);p.mode=unsigned(mode);
        p.angle_err=offset;p.speed_err=werr;p.mechanical_counts=counts;
        p.rise={along-across/2,along+across/2,along};
        p.fall={along+across/2,along-across/2,along};
        return p;
    }
};
// The threshold model stores the first input that produces at least
// code i+1, relative to its ideal transition i-2047.5. Equal thresholds
// are allowed. They correspond to skipped codes. The final two words
// hold the input gain and offset. Binary comparisons are checked separately.
int successive(const float *a,double x) {
    auto n=int(std::clamp(x+2048.5,0.,4095.));
    while(n>0 && x<n-2048.5+double(a[n-1]))--n;
    while(n<4095 && x>=n-2047.5+double(a[n]))++n;
    return n-2048;
}
struct Channel {
    const Task &t;
    const Front &actual;
    const ECorrection &proposal;
    const bool transitions;
    double residual[3]={};
    Converter rand;
    double white;
    int extreme=0;
    double sum_noise=0.;
    explicit Channel(const Task &spec,const Front &analog,const ECorrection &fit,
                     std::uint64_t seed,bool stepped):
                     t(spec),actual(analog),proposal(fit),transitions(stepped) {
        rand.state=seed;
        need(t.noise>=0 && t.rho>=0 && t.rho<1,"noise law");
        white=t.noise*std::sqrt(1.-t.rho*t.rho);
    }
    int operator()(int k,double amp,double pole,double) {
        // The calibrated channel map is separate from the physical input.
        // The latter includes ADC transfer error and a common-mode sensitivity.
        double x=(amp*(1+(1-k)*t.jitter)+pole*t.effect)/t.signal;
        residual[k]=t.rho*residual[k]+white*rand.noise();
        sum_noise+=residual[k]*residual[k];
        int code;
        if(transitions) {
            code=successive(actual[k],x*actual[k][4095]+actual[k][4096]+residual[k]);
        } else {
            double point=std::clamp(x+2048.,0.,4095.999999);
            int n=int(point);
            double err=actual[k][n]+(point-n)*(actual[k][n+1]-actual[k][n]);
            code=int(std::clamp(std::floor(x+err+residual[k]+.5),-2048.,2047.));
        }
        extreme=std::max(extreme,std::abs(code));
        // Only the nominal 12-bit signed conversion reaches e_correct.
        return e_correct(&proposal,unsigned(k),code);
    }
};
struct Bands {
    double x[steps];
    double mean=0.;
    void put(int n,double a) {x[n]=a;mean+=a/steps;}
    double noise() const {
        double energy=0.;
        for(int i=1;i<=10;++i) {
            // Whole 100 ms record. Include all 10 Hz bins up through 100 Hz.
            C root=rot(tau*i/steps),power=1.,sum=0.;
            for(double a:x) {
                sum+=(a-mean)*power;
                power*=root;
            }
            energy+=2*std::norm(sum);
        }
        return std::sqrt(energy)/steps;
    }
};
struct Output {
    double peak,steady_peak,field_peak,instant,mean,observed,mean_u;
    double band,sensor_band,worst,sse,i2,power,balance,extreme,noise_probe;
    double limited,age,spare,hold,abs95;
};
int trial(const Task &t,const Front &actual,const ECorrection &lut,std::uint64_t seed,
          Output &out,double *waves,bool steps_mode) {
    if(!e_map_ok(&lut))return 256;
    const Case p=t.profile();
    Readout ctrl(p);
    for(auto &v:ctrl.cal.amperes)v=float(t.expected/32.);
    if(!e_cal_ok(&ctrl.cal))return 512;
    Rotor r(p);
    Channel adc(t,actual,lut,seed,steps_mode);
    Buffer buffers[3];
    Bands true_q,estimate;
    double errors[steps],slide=0.;
    constexpr int prime=100, discard=300, start=prime+discard;
    out.age=p.age()*tick*1e6;out.spare=p.spare()*1e6;
    for(int k=0;k<start+steps;++k) {
        auto &b=buffers[k%3];
        double prescription=k<2?0:(k<prime?t.a:t.b);
        unsigned fault=ctrl.update(k,prescription,b.command,
                      k<2?nullptr:&buffers[(k-2)%3],k<2?nullptr:&buffers[(k-1)%3]);
        if(fault)return int(fault);
        out.limited+=b.command.limited;
        auto e=r.capture(k,b,adc);
        out.balance=std::max(out.balance,std::abs(e.balance()));
        out.peak=std::max(out.peak,e.peak_A);
        C qu=e.amp_s/tick;
        if(waves) {
            double record[columns]={k*tick,prescription,qu.real(),ctrl.frame.current.x,
                 qu.imag(),ctrl.frame.current.y,e.peak_A,e.sum_i2_s/tick,e.electrical_J/tick,
                 b.command.volts.x,b.command.volts.y,double(b.command.limited)};
            std::memcpy(waves+columns*k,record,sizeof(record));
        }
        if(k<start)continue;
        int idx=k-start;
        true_q.put(idx,qu.real());
        estimate.put(idx,ctrl.frame.current.x);
        double err=qu.real()-t.b;
        errors[idx]=std::abs(err);
        out.mean_u+=qu.imag()/steps;
        out.field_peak=std::max(out.field_peak,std::abs(qu.imag()));
        out.instant=std::max(out.instant,std::abs(err));
        out.steady_peak=std::max(out.steady_peak,e.peak_A);
        out.i2+=e.sum_i2_s/(tick*steps);
        out.power+=e.electrical_J/(tick*steps);
        slide+=err;
        if(idx>=20)slide-=true_q.x[idx-20]-t.b;
        if(idx>=19)out.worst=std::max(out.worst,std::abs(slide/20));
        out.sse+=err*err;
    }
    out.sse=std::sqrt(out.sse/steps);
    std::nth_element(errors,errors+1899,errors+steps);
    out.abs95=errors[1899];
    out.mean=true_q.mean;out.observed=estimate.mean;
    out.band=true_q.noise();out.sensor_band=estimate.noise();
    out.extreme=adc.extreme;
    out.noise_probe=std::sqrt(adc.sum_noise/((start+steps)*3.*p.n));
    for(auto &v:r.sensor)out.hold+=double(v.held)/v.read/3;
    need(out.balance<1e-9 && out.i2>=0,"invalid electrical solve");
    return 0;
}
}
extern "C" int steps_probe(const float *a,int len,const double *input,int count,int *dest) {
    if(!a || !input || !dest || len!=4097 || count<1)return -1;
    for(int i=0;i<count;++i) {
        if(!std::isfinite(input[i]))return -2;
        dest[i]=meter::successive(a,input[i]);
    }
    return 0;
}
extern "C" int measure(const double *args,int count,const float *physical,int points,
                       const short *digital,int entries,std::uint64_t seed,double *result,int quantity,
                       double *wave,int samples) {
    using namespace meter;
    static_assert(sizeof(short)==2);
    // An extra argument selects a converter with discrete transitions.
    bool stepped=count==int(sizeof(Task)/sizeof(double))+1;
    if(!args || !physical || !digital || !result ||
       (!stepped && count!=int(sizeof(Task)/sizeof(double))) || (stepped && args[count-1]!=1.) ||
       points!=3*octets || entries!=3*4096 || quantity!=int(sizeof(Output)/sizeof(double)) ||
       (wave && samples!=2400*columns))return -1;
    for(int i=0;i<count;++i)if(!std::isfinite(args[i]))return -2;
    for(int i=0;i<points;++i)if(!std::isfinite(physical[i]) || std::abs(physical[i])>512)return -3;
    Task t{}; Front curve; ECorrection map; Output out{};
    std::memcpy(&t,args,sizeof(t));
    std::memcpy(&map,digital,sizeof(map));
    std::memcpy(&curve,physical,sizeof(curve));
    if(stepped)for(auto &a:curve) {
        if(a[4095]<.5 || a[4095]>1.5)return -6;
        for(int i=1;i<4095;++i)if(1.+double(a[i])-a[i-1]<0)return -7;
    }
    if(t.carriers<1 || t.carriers>5 || t.N<1 || t.N>128 || t.M<1 || t.M>t.N ||
       t.signal<1e-7 || t.mode<0 || t.mode>15 || t.expected<1e-7)return -4;
    try {
        auto state=trial(t,curve,map,seed,out,wave,stepped);
        std::memcpy(result,&out,sizeof(out));
        return state;
    } catch(...) {return -5;}
}
