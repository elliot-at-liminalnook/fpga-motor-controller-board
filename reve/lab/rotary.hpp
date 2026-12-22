#pragma once
// Couple a dynamically moving load to the compiled split pulse controller.
// Included after slots.cpp inside an isolated test translation unit.
namespace rotary {
using rotation::tick;
using rotation::Point;
using rotation::lattice;
using rotation::C;
using rotation::need;
struct Motor {
    double initial,pairs,K,phase,ripple[5][3],sensor_zero,sensor_sign,
           offset[4][3],delay,counts,thermal,scale;
    // Omit triplen magnetic harmonics, which appear in all phases together.
    // Negative-sequence harmonics rotate the opposite way.
    Point at(double x,double v) const {
        double a=phase+pairs*x;
        C axis(std::cos(a),std::sin(a)),gradient=axis;
        for(auto &p:ripple){
            int degree=int(p[0]);
            if(degree%3){
                double arg=degree*a+p[2];
                gradient+=C(std::cos(arg),degree%3==1?std::sin(arg):-std::sin(arg))*p[1];
            }
        }
        gradient*=K*thermal/1.5;
        return {v,axis.real(),axis.imag(),gradient.real(),gradient.imag()};
    }
    int position(double x,double noise) const {
        double angle=sensor_zero+sensor_sign*x+noise;
        for(auto &term:offset)angle+=term[0]*std::sin(term[1]+x*term[2]);
        constexpr double circle=2.*std::numbers::pi;
        int word=int(std::nearbyint(angle*(counts/circle)));
        return int(std::nearbyint(word*(16384./counts)))&16383;
    }
};

// Arrays are passed as contiguous doubles through the test adapter only.
struct Buffers {
    const double *settings,*guide,*applied,*law,*motor,*noise;
    const ETracker *tracker;
    std::uint64_t seed;
    int sizes[6];
};
template<class T> T load(const double *v,int size) {
    need(sizeof(T)==sizeof(double)*size && v,"rotary size");
    T y{};
    std::memcpy(&y,v,sizeof(y));
    return y;
}

struct Axis {
    detail::Choice profile;
    detail::Configuration driver;
    bench::Settings settings;
    slots::Tuning tuning;
    Motor rotor;
    const double *noise;
    int length;
    std::unique_ptr<slots::State> system;
    std::unique_ptr<short_test::Prepared> pulse;
    double angle[16]{};
    std::uint32_t transfer=0,servo=0;
    unsigned fault=0;
    int enabled=0;
    static constexpr unsigned settle=200;
    EAngleArrival deliver(unsigned id,double x,double dx) const {
        unsigned value=unsigned(rotor.position(x,dx));
        value|=e_odd16(value)<<15;
        EAngleArrival sample{};
        sample.kind=EA_AS5047;
        sample.serial=0xfffffedcu+id;
        sample.received=0xfffff000u+id*50u;
        sample.capture=sample.received-8u;
        sample.length=2;sample.data[0]=std::uint8_t(value>>8);
        sample.data[1]=std::uint8_t(value);
        return sample;
    }
    explicit Axis(const Buffers& b):driver(load<detail::Configuration>(b.applied,b.sizes[2])),
        settings(load<bench::Settings>(b.settings,b.sizes[0])),
        tuning(load<slots::Tuning>(b.law,b.sizes[3])),rotor(load<Motor>(b.motor,b.sizes[4])),
        noise(b.noise),length(b.sizes[5]) {
        prepared_clock=true;divide_ticks=4;
        need(rotor.delay>0. && rotor.delay<12. && rotor.counts>=512. &&
            b.tracker->kind==EA_AS5047 && b.tracker->transport_us==8 &&
            profile.prepare(b.guide,b.sizes[1],driver),"profile and sensor timing");
        need(rotor.pairs==settings.pairs && settings.perfect==0.,"rotary setup");
        system=std::make_unique<slots::State>(profile,settings,*b.tracker,driver,b.seed,0,0,tuning);
        auto& plan=system->core;
        for(auto &z:angle)z=rotor.initial;
        for(unsigned i=0;i<settle;i++){
            EEstimate ignored{};
            auto frame=deliver(i,rotor.initial,noise[i*2]);
            unsigned code=e_track(b.tracker,&plan.memory.shaft,&frame,frame.received,
                                   plan.local.back,&ignored);
            if(code && code!=ET_WARM) {fault=code;return;}
        }
        transfer=settle;
        pulse=std::make_unique<short_test::Prepared>(*system,0,0.f);
    }
    bench::Record next(double position,double speed,double acceleration,double amps,
                       double bus,double observed) {
        bench::Record report{};
        if(fault)return report;
        need(transfer<unsigned(length),"short noise history");
        double local=position+rotor.initial;
        angle[servo&15u]=local;
        double age=rotor.delay+noise[2*transfer+1];
        need(age>0. && age<14.,"noncausal position");
        unsigned ago=unsigned(age);
        double u=age-ago;
        double past=(1.-u)*angle[(servo-ago)&15u]+u*angle[(servo-ago-1)&15u];
        auto frame=deliver(transfer,past,noise[2*transfer]);
        double command[4]={amps,observed,bus,1.};
        // The plant extrapolates over 50 us using the last acceleration.
        // Only a completed past observation enters the control task.
        Point field[lattice+3]{};
        for(int j=0;j<lattice+3;j++) {
            double t=(j-1)*tick/lattice;
            field[j]=rotor.at(local+t*(speed+.5*t*acceleration),speed+t*acceleration);
        }
        slots::Extra aux{};
        fault=pulse->row(servo,&frame,field,command,frame.received,report,aux);
        ++servo;++transfer;
        if(!fault)++enabled;
        return report;
    }
};
}
