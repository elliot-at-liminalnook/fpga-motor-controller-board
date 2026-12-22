#pragma once
// Planar balancing task. Measured fields enter eb_loop. Only the plant
// and the independent score keeper see hidden body or motor properties.
#include "pendulum.hpp"
#include <cstring>
#include <type_traits>
namespace pendulum {
struct Installation {
    Body body;
    double start,push,lever,offset,slope,drift,mislevel,uncertainty,accel_error;
    double imu_lag,encoder_lag,phase,counts,encoder_bias;
    double supply,hold,drop_begin,drop_end,remote,delay,subdiv,cut,loss,blind;
    double ohms,L,K,bandwidth,friction_amp,friction_phase;
};
struct Readout {
    double kp[4],pole,smooth,lp,lever,radius,per_count,ceiling,estimator;
    EBProfile get() const {
        return {{float(kp[0]),float(kp[1]),float(kp[2]),float(kp[3])},
            float(pole),float(smooth),float(lp),float(lever),float(radius),float(per_count),
            float(ceiling),unsigned(estimator)};
    }
};
struct Observation {
    double time,command,requested,raw,pitch,position,speed,rate,imu,imu_stamp,enc,age,
      status,live,reject,torque,mean,peak,bus,winding,motor,rms,clip,ripple,
      load,theta,x,v,w,omega,contact,weight,energy,output,external,friction,drift,substep;
};
struct Sample {double speed,imu,encoder;};
inline int wrap(int n){return int(unsigned(n)&31);}
inline double code(double value,double scale) {
    return scale*std::clamp(std::nearbyint(value/scale),-32768.,32767.);
}

struct Input {
    Sample samples[32]{};
    EBRead current{};
    int packet=-100;
    int initial=0;
    void save(int k,const Installation& b,const State& y,State a) {
        const auto &m=b.body;
        double track=y.shaft(m)+b.start;
        double raw=track*m.r;
        double point=y.theta+b.mislevel;
        double force=std::cos(point)*a.v-g*std::sin(point)+b.lever*a.w;
        samples[wrap(k)]={y.w,force,raw};
    }
    Sample at(double t) const {
        double q=t/dt;
        int i=int(std::floor(q));
        double part=q-double(i);
        Sample a=samples[wrap(i)],b=samples[wrap(i+1)];
        return {a.speed+(b.speed-a.speed)*part,a.imu+(b.imu-a.imu)*part,
                a.encoder+(b.encoder-a.encoder)*part};
    }
    EBRead read(int k,const Installation& b,const double *noise,bool allowed) {
        constexpr double period=1./1666;
        double t=dt*k;
        int number=int(std::floor((t-b.imu_lag)/period-b.phase));
        current.tick=unsigned(k);
        current.valid=1;
        current.authorized=allowed;
        if(number!=packet && !(b.blind==1. && k>=1200)){
            double when=period*(number+b.phase);
            auto s=at(when);
            double gyro=s.speed*(1.+b.slope)+b.offset+t*b.drift+noise[0];
            current.gyro=float(code(gyro,.0175*tau/360.));
            current.forward=float(code(s.imu+b.accel_error+noise[1],g*.000122));
            current.imu_us=unsigned(int(std::round(when*1.e6)));
            packet=number;
        }
        if(!(b.blind==2. && k>=1200)) {
            auto s=at(t-b.encoder_lag);
            double raw=s.encoder/b.body.r;
            double d=(raw+.0008*std::sin(4.*raw+.41))*b.counts/tau;
            int enc=int(std::nearbyint(d+b.encoder_bias));
            if(!k)initial=enc;
            current.counts=enc-initial;
            current.encoder_us=unsigned(int(std::round((t-b.encoder_lag)*1.e6)));
        }
        return current;
    }
};
struct Record {
    double amps=0,peak=0,bus=0,loss=0,shaft=0,rms=0,clip=0,ripple=0;
    void add(Record a,double portion){
        amps+=portion*a.amps;
        peak=std::max(peak,a.peak);
        bus+=portion*a.bus;loss+=portion*a.loss;shaft+=portion*a.shaft;
        rms+=portion*a.rms;clip+=portion*a.clip;
        ripple=std::max(ripple,a.ripple);
    }
};

struct Reduced {
    double amps=0.;
    int fault=0;
    double drive(const Installation& p,State x,double request,bool active,double step_s,
                 Record& tick){
        double speed=x.relative(p.body);
        double emf=p.K*speed/1.5;
        double voltage=.84*p.supply/std::sqrt(3.);
        double decay=std::exp(-step_s*p.ohms/p.L);
        double target=request+(amps-request)*std::exp(-step_s*tau*p.bandwidth);
        double upper=amps*decay+((voltage-emf)/p.ohms)*(1.-decay);
        double lower=amps*decay+((-voltage-emf)/p.ohms)*(1.-decay);
        double next=active?std::clamp(target,lower,upper):0.;
        tick.clip=active && target!=next;
        tick.amps=active?(next+amps)*.5:0.;
        tick.peak=active?std::max(std::abs(amps),std::abs(next)):0.;
        tick.ripple=active?std::abs(next-amps):0.;
        tick.rms=1.5*tick.amps*tick.amps;
        tick.loss=p.ohms*tick.rms;
        tick.shaft=tick.amps*p.K*speed;
        tick.bus=tick.shaft+tick.loss+(active?.75*p.L*(next*next-amps*amps)/step_s:0.);
        amps=next;
        return tick.amps*p.K;
    }
};

// Pairs are mirror symmetric in straight travel. The supplied actuator
// returns a single wheel torque and its own electrical observations.
template<class Axis> int interact(const Installation &p,const EBProfile& program,
        int n,const double* noise,Axis& axis,double* result) {
    Input input{};
    const auto &b=p.body;
    EBState memory{};
    EBOutput response{};
    memory.datum=float(p.start+p.uncertainty);
    memory.offset=0.f;
    State state{0.,p.start,0.,0.};
    for(int i=-32;i<=0;i++)input.save(i,p,state,State{});
    double initial=state.energy(b),work=0.;
    std::array<float,256> messages{};
    int latest=-1;
    int cuts=-1;
    int sub=int(p.subdiv);
    if(sub<1 || sub>80 || p.imu_lag<0. || p.imu_lag>.009 ||
         p.encoder_lag<0. || p.encoder_lag>.009 || p.phase<0 || p.phase>=1 ||
         p.delay<0 || p.delay>250 || p.hold<2 || p.hold>2000 ||
         b.I<=0. || b.M<=0. || b.r<=0. || b.m<=0. || p.L<=0. || p.ohms<=0.)return -1;
    for(int k=0;k<n;k++){
        double time=dt*k;
        bool got=!(k%2) && !(k>=p.drop_begin && k<p.drop_end);
        if(got)latest=k;
        bool authorized=latest>=0 && k-latest<p.hold && (p.cut<0. || k<p.cut) && !axis.fault;
        auto read=input.read(k,p,noise+k*2,authorized);
        unsigned rejected=eb_loop(&program,&read,&memory,&response);
        messages[k%256]=response.request;
        int when=p.remote ? int(latest)-int(p.delay):k;
        double demand=when<0?0.:messages[when%256];
        if(rejected && cuts<0)cuts=k;
        if(cuts>=0)demand=0.;
        double push=(k>=1200 && k<1300)?p.push:0.;
        Result integrated{};
        Record sample{};
        const double h=dt/sub;
        State acceleration{};
        double moment=0.,mech=0.,prior=state.energy(b);
        for(int j=0;j<sub;j++) {
            Record y{};
            double motor=axis.drive(p,state,demand,cuts<0,h,y);
            if(axis.fault && cuts<0)cuts=k;
            sample.add(y,1./sub);
            // Torque ripple from mechanical position has zero mean over a turn.
            double cog=p.friction_amp*std::sin(90.*state.shaft(b)+p.friction_phase);
            double torque=(2.-p.loss)*motor-2.*cog;
            moment+=torque/sub;
            auto next=step(b,state,torque,push,h,integrated);
            acceleration=system(b,next,torque,push).derivative;
            mech+=h*torque*.5*(state.relative(b)+next.relative(b));
            state=next;
        }
        auto &m=integrated;
        double error=state.energy(b)-prior-m.work-m.push+m.heat;
        work+=m.work+m.push-m.heat;
        input.save(k+1,p,state,acceleration);
        if(!std::isfinite(state.energy(b)+error+mech))return -2;
        Observation y{time,demand,response.request,response.raw,memory.pitch,memory.position,
            memory.speed,read.gyro,read.forward,double(int32_t(read.imu_us))*.000001,
            double(read.counts),double(k-latest),double(rejected),double(cuts<0),double(axis.fault),
            moment,sample.amps,sample.peak,sample.bus,sample.loss,sample.shaft,sample.rms,sample.clip,
            sample.ripple,push,state.theta,state.x,state.v,state.w,state.relative(b),m.peak,m.normal,
            state.energy(b)-initial,m.work,m.push,m.heat,state.energy(b)-initial-work,error};
        std::memcpy(result+sizeof(y)/sizeof(double)*k,&y,sizeof(y));
        if(std::abs(state.theta)>.70 || std::abs(state.x)>1.5)return k+1;
    }
    return n;
}

template<class Axis> int checked(const double* body,int cols,const double* gains,int width,
                      int n,const double* noise,Axis& axis,double* result,int stride) {
    if(cols!=int(sizeof(Installation)/sizeof(double)) || width!=int(sizeof(Readout)/sizeof(double))
          || stride!=int(sizeof(Observation)/sizeof(double)) || n<1 || n>24000)return -5;
    Installation p{};Readout gdata{};
    std::memcpy(&p,body,sizeof(p));
    std::memcpy(&gdata,gains,sizeof(gdata));
    return interact(p,gdata.get(),n,noise,axis,result);
}
}
