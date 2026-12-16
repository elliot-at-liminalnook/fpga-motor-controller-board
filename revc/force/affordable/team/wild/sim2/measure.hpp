#pragma once
#include "plant.hpp"

namespace study {
// Only these observations, a command and stored settings are released
// to the controller. Preserve a named boundary as sensor models evolve.
struct Readings {
    double angle=0.,time_angle=-1., raw=0.,time_force=-1.,temperature=0.;
    double power=0.,side=0.,accel=0.;
    Vector phase{};
    bool fresh=false;
};

struct Sample {
    double time=0.,value=0.;
};

struct Instruments {
    const World& w;
    const Rig& r;
    Noise shaft,adc,sense;
    Readings latest{};
    std::array<Sample,128> angle{},force{};
    int cycle=0;
    double next=0.,a=0.,b=0.,c=0.,za=0.,zb=0.,zc=0.,returning=0.,relax=0.,low_returning=0.;
    double white1=0.,white2=0.;
    bool clipped=false;
    Instruments(const Program& p):w(p.w),r(p.r),shaft(w.seed,19843),adc(w.seed,13456),
          sense(w.seed,16742) {
        require(whole(r.read_delay,0,100) && whole(r.latency,0,100) &&
                whole(r.force_period,1,100) && r.encoder_hz>0 && r.encoder_hz<=fs &&
                r.sensor_range>0. && r.force_code>0. && r.adc_A>0. &&
                r.adc_range>0. && r.resolution>0. && r.force_rms>=0. &&
                r.rms_A>=0. && r.noise_color>=0.,"invalid readout");
        // Initialize the position pipeline from a powered stationary read.
        double initial=encode(w.theta,0.);
        latest.angle=initial;
        for(auto& s:angle) s={0.,initial};
        for(auto& s:force) s={-1.,0.};
    }
    double encode(double x,double i) {
        double step=r.resolution*w.ratio;
        double distortion=w.angle_bias+w.shape_deg*std::sin(x)+w.third_deg*std::sin(3.*x);
        double v=x+touch::rad*(distortion+w.sigma_deg*shaft.unit()+r.pickup*i);
        // Continuous unwrap assumes successful counting and is faulted
        // explicitly in the bad-angle studies.
        return std::round(v/step)*step;
    }
    Vector converters(Vector i) {
        auto observe=[&](double y,double zero) {
            double x=w.adc_gain*y+zero+r.rms_A*adc.unit();
            if(abs(x)>=r.adc_range) clipped=true;
            return r.adc_A*std::round(clamp(x,-r.adc_range,r.adc_range)/r.adc_A);
        };
        if(r.brushed) return {observe(i.a,w.offset),0.};
        auto m=i.phases();
        double x=observe(m[0],w.offset),y=observe(m[1],-.45*w.offset);
        double z=observe(m[2],-.55*w.offset);
        return Vector::neutral(x,y,z);
    }
    void collect(int tick,const Frame& u,const Motor& m,Log& z) {
        double t=(tick+1)*dt;
        // The archived first trial advanced a floating deadline. Keep
        // that irregular schedule reproducible. New tests use counts.
        bool sample=r.regular ?
            (std::floor((tick+1)*r.encoder_hz/fs)>std::floor(tick*r.encoder_hz/fs)) :
            t>=next;
        if(sample) {
            angle[tick%128]={t,encode(m.angle(),m.measured.a)};
            if(!r.regular) {do next+=1./r.encoder_hz; while(next<=t);}
        } else angle[tick%128]=angle[(tick+127)%128];
        Sample enc=angle[(tick+128-int(r.read_delay))%128];
        latest.angle=enc.value;
        latest.time_angle=enc.time;
        latest.phase=converters(m.measured);
        latest.power=w.bus*u.supply*(1.+r.voltage_bias);
        latest.temperature=u.thermometer;
        latest.side=u.side_read;
        latest.accel=u.reference_a;
        clipped|=(abs(z.bridge)>r.sensor_range || z.over!=0.);
        // Bridge response includes a small closed hysteresis loop with
        // a 0.20 N reversal width and a slower relaxing term.
        const double f=z.bridge;
        returning=clamp(returning,f-.10,f+.10);
        relax+=dt/.35*(f-relax);
        double x=f/r.sensor_range;
        double hysteresis=r.memory*(f-returning)*10.;
        if(r.dual_N>0.) {
            const double w2=std::min(.10,.5*r.dual_N);
            const double fl=clamp(f,0.,r.dual_N);
            low_returning=clamp(low_returning,fl-w2,fl+w2);
            if(f<r.dual_N) hysteresis=r.dual_memory*(fl-low_returning)/w2;
        }
        double raw=f*r.beta+r.bias+r.nonlin*x*x+r.temp0*u.temperature+
                r.temp1*u.temperature*x+r.shear*u.tangent+r.offcenter*u.offset_mm*f+
                hysteresis+r.relax*(relax-f)+u.fault;
        // CIC at the controller frame rate with differential delay one.
        // Three cascaded running means prevent integrator overflow on
        // long runs. The first two noisy startup conversions are withheld.
        const int n=int(r.force_period),i=tick%n;
        a+=(raw-na[i])/n; na[i]=raw;
        b+=(a-nb[i])/n; nb[i]=a;
        c+=(b-nc[i])/n; nc[i]=b;
        force[tick%128]=force[(tick+127)%128];
        if(++cycle==n) {
            cycle=0;
            double e=sense.unit();
            // Three taps have unit power and long-window variance
            // approaching that of the steady third-order filter.
            double correlated=.90361518*e+.42801688*white1+.01676766*white2;
            white2=white1;
            white1=e;
            double input=c+r.force_rms*(r.noise_color?correlated:e);
            if(tick+1>=3*n) force[tick%128]={t,std::round(input/r.force_code)*r.force_code};
        }
        Sample y=force[(tick+128-int(r.latency))%128];
        latest.fresh=(y.time>latest.time_force);
        latest.raw=y.value;
        latest.time_force=y.time;
        z.over=clipped;
    }
    double na[100]{},nb[100]{},nc[100]{};
};
} // namespace study
