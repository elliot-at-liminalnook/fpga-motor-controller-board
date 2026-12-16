#pragma once
#include "../../../../bench/axis.hpp"  // control copy: path adjusted for team/control/sim
#include <cstdio>

namespace study {
using touch::dt;
using touch::fs;
using touch::tau;
using touch::sq;
using touch::require;
using touch::whole;
using touch::Vector;
using touch::World;
using touch::Loop;
using touch::Frame;
using touch::Trace;
using touch::Noise;
using touch::Map;
using std::min;
using std::max;
using std::clamp;
using std::abs;
constexpr double gf=.00980665;

#define FIELD(k,default_value) double k;
struct Rig {
#include "rig.def"
};
struct Law {
#include "law.def"
};
struct Log {
#include "readout.def"
};
#undef FIELD

struct Program {
    World w;
    Loop c;
    Rig r;
    Law law;
    Map cog,potential,learned;
};
inline Program parse(int count,const double* dob, int n,const double* maps) {
    require(n>=512 && n<=1048576,"wrong magnet table");
    for(int j=0;j<3*n;++j) require(std::isfinite(maps[j]),"nonfinite table entry");
    require(count==int((sizeof(World)+sizeof(Loop)+sizeof(Rig)+sizeof(Law))/sizeof(double)),
            "profile length");
    const double* p=dob;
    auto load=[&](auto& field){
        using T=std::remove_reference_t<decltype(field)>;
        constexpr int k=int(sizeof(T)/sizeof(double));
        field=touch::unpack<T>(p,k);
        p+=k;
    };
    Program a{};
    load(a.w);load(a.c);load(a.r);load(a.law);
    a.cog={maps,n};a.potential={maps+n,n};a.learned={maps+2*n,n};
    if(a.r.legacy) touch::check(a.w,a.c);
    return a;
}

template<typename T> inline void emit(const T& src,int width,double* dst) {
    static_assert(std::is_trivially_copyable<T>::value);
    require(width==int(sizeof(T)/sizeof(double)),"trace length");
    std::memcpy(dst,&src,sizeof(T));
    for(int i=0;i<width;++i) require(std::isfinite(dst[i]),"nonfinite trace");
}

struct Original {
    touch::Axis ref;
    explicit Original(const Program& device)
        : ref(device.w,device.c,device.cog,device.potential,device.learned) {}
    Log step(Frame u) {
        Trace y=ref.step(u);
        Log z{};
        z.request=y.request;z.estimated=y.estimated;z.sensed=y.sensed;
        z.actual=y.actual;z.peak=y.peak;z.least=y.least;
        z.x=y.x;z.v=y.v;z.encoder=y.encoder;z.velocity=y.velocity;
        z.finger=y.finger;z.speed=y.speed;z.carrier=y.carrier;z.carrier_speed=y.carrier_speed;
        z.digital=y.digital;z.over=y.over;z.bridge=y.bridge;z.max_amp=y.max_amp;
        z.heat=y.heat;z.source=y.source;z.work=y.work;z.energy=y.energy;z.loss=y.loss;
        z.joint=y.joint;z.resistance=y.resistance;z.amps=y.amps;z.q=y.q;z.q_adc=y.q_adc;
        z.raw_angle=y.encoder;z.shear=u.side_read;
        z.foot=y.foot;z.behind=y.beam_force;z.stable=1.;
        return z;
    }
};
} // namespace study
