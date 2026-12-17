// Local in-process simulation only. Never calls a hardware interface.
#include "control.hpp"

namespace study {
struct Bench {
    Motor m;
    explicit Bench(const Program& p):m(p) {}
    Log step(Frame u) {
        Log z{};
        m.advance(u,{{u.current,0.},false},z);
        return z;
    }
};

template<class Axis>
void replay(const Program& p,int n,int width,const double* stim,int size,double* data){
    Axis device(p);
    require(n>0 && n<=5000000,"bad duration");
    for(int j=0;j<n;++j) {
        Frame u=touch::unpack<Frame>(stim+width*j,width);
        emit(device.step(u),size,data+size*j);
    }
}
}
extern "C" int trial(int nconf,const double* values,int nt,const double* maps,
                     int n,int width,const double* frames,int out,double* result,
                     char* reason,unsigned limit) {
    try {
        auto p=study::parse(nconf,values,nt,maps);
        if(p.r.legacy) study::replay<study::Original>(p,n,width,frames,out,result);
        else if(p.law.mode==-1.) study::replay<study::Bench>(p,n,width,frames,out,result);
        else study::replay<study::Candidate>(p,n,width,frames,out,result);
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(reason,limit,"%s",e.what());
        return 1;
    }
}
#include "pair.hpp"
