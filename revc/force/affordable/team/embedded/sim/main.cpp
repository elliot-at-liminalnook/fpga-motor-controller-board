// Local in-process simulation only. Never calls a hardware interface.
// Embedded-study copy: dispatches to the frozen Candidate unless an
// embedded-study field (precision, protection, faults, timing) is set.
#include "embedded.hpp"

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
    using namespace study;
    try {
        auto p=study::parse(nconf,values,nt,maps);
        const Law& c=p.law;
        const bool timing=c.jitter_ticks!=0. || c.inner_div!=1.;
        const bool extra=c.precision!=0. || c.protect!=0. || p.r.fault!=0. || timing;
        emb::kind=0; emb::frac=24;
        if(p.r.legacy) study::replay<study::Original>(p,n,width,frames,out,result);
        else if(c.mode==-1.) study::replay<study::Bench>(p,n,width,frames,out,result);
        else if(!extra) study::replay<study::Candidate>(p,n,width,frames,out,result);
        else if(c.precision==0. && !timing)
            study::replay<emb::ECandidate<study::Servo>>(p,n,width,frames,out,result);
        else {
            require(whole(c.precision,0,3) && whole(c.frac_bits,4,30),"precision");
            emb::kind=c.precision<=1. ? 0 : int(c.precision)-1;
            emb::frac=int(c.frac_bits);
            study::replay<emb::ECandidate<emb::EServo>>(p,n,width,frames,out,result);
            emb::kind=0;
        }
        return 0;
    } catch(const std::exception& e) {
        emb::kind=0;
        std::snprintf(reason,limit,"%s",e.what());
        return 1;
    }
}
extern "C" void op_counts(double* out) {
    for(int p=0;p<2;++p) for(int k=0;k<study::emb::NOPS;++k)
        out[p*study::emb::NOPS+k]=study::emb::ops[p].n[k];
}
extern "C" void reset_counts() {
    study::emb::ops[0]={}; study::emb::ops[1]={};
}
