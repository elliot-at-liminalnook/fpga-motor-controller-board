// Repeat the meter loop with a diagnostic tap on the three signed readings.
// The file included here is a frozen, local emulator. Compile this file alone.
#include "meter.cpp"

namespace probe {
using namespace meter;
// Contiguous full periods align every phase sample. The acquisition uses
// the same 75 corrected simultaneous triples that feed control. No winding
// truth, pulse width estimate, noise state or instantaneous angle is exported.
int observe(const Task &t,const Front &f,const ECorrection &map,std::uint64_t seed,
            double *dest,bool discrete) {
    need(e_map_ok(&map),"invalid table");
    Case p=t.profile();
    Readout ctrl(p);
    for(auto &v:ctrl.cal.amperes)v=float(t.expected/32.);
    need(e_cal_ok(&ctrl.cal),"scale");
    Rotor machine(p);
    Channel sample(t,f,map,seed,discrete);
    Buffer buffers[3];
    for(int n=0;n<400+steps;++n) {
        auto &b=buffers[n%3];
        double request=n<2?0:(n<100?t.a:t.b);
        unsigned stop=ctrl.update(n,request,b.command,n<2?nullptr:&buffers[(n-2)%3],
                                 n<2?nullptr:&buffers[(n-1)%3]);
        if(stop)return int(stop);
        machine.capture(n,b,sample);
        if(n<400)continue;
        EIntegral z;
        e_begin(&z);
        for(int k=0;k<p.n;++k)e_measure(&z,&ctrl.cal,b.samples[k].code);
        if(z.clip || b.command.limited)return 65536;
        for(int k=0;k<3;++k)*dest++=z.sum[k]*double(ctrl.cal.amperes[k])/z.taken;
    }
    return 0;
}
}
extern "C" int three_phase(const double *args,int count,const float *physical,int points,
      const short *digital,int entries,std::uint64_t seed,double *out,int n) {
    using namespace meter;
    bool stepped=count==int(sizeof(Task)/sizeof(double))+1;
    if(!args || !physical || !digital || !out || n!=steps*3 ||
       (!stepped && count!=int(sizeof(Task)/sizeof(double))) ||
       (stepped && args[count-1]!=1.) || points!=3*octets || entries!=3*4096)return -1;
    for(int k=0;k<count;++k)if(!std::isfinite(args[k]))return -2;
    for(int k=0;k<points;++k)if(!std::isfinite(physical[k]) || std::abs(physical[k])>512)return -3;
    Task t{}; Front curve; ECorrection map;
    std::memcpy(&t,args,sizeof(t));
    std::memcpy(&curve,physical,sizeof(curve));
    std::memcpy(&map,digital,sizeof(map));
    if(t.N!=75 || t.M!=50 || t.carriers!=3 || t.signal<1.e-7 || t.expected<1.e-7)return -4;
    try {return probe::observe(t,curve,map,seed,out,stepped);}
    catch(...) {return -5;}
}
