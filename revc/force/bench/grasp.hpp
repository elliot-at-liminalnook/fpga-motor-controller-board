#pragma once
#include "axis.hpp"
#include "coordinate.hpp"

namespace touch {
inline void assembly(int nw,const double* world,int nc,const double* loop,
        int nt,const double* maps,int n,int ni,const double* input,int no,double* output,
        int ns,const double* skin,int nb,const double* body,int nm,const double* path,
        int nsensor,const double* sensor,int nr,const double* rule,
        int nq,double* capture) {
    require(nt>=512 && nt<=1048576 && n>0 && n<=2000000, "grasp dimensions");
    require(nq==int(sizeof(Capture)/sizeof(double)) && no==int(sizeof(Trace)/sizeof(double)),
            "grasp output schema");
    for(int j=0;j<6*nt;++j) require(std::isfinite(maps[j]),"table entry");
    const auto wl=unpack<World>(world,nw),wr=unpack<World>(world+nw,nw);
    const auto cl=unpack<Loop>(loop,nc),cr=unpack<Loop>(loop+nc,nc);
    check(wl,cl);
    check(wr,cr);
    const Object o=unpack<Object>(body,nb);
    Block object(o,unpack<Shear>(skin,ns),unpack<Shear>(skin+ns,ns));
    Axis left(wl,cl,{maps,nt},{maps+nt,nt},{maps+2*nt,nt});
    Axis right(wr,cr,{maps+3*nt,nt},{maps+4*nt,nt},{maps+5*nt,nt});
    const double* other=input+n*ni;
    const auto settings=unpack<Tactile>(sensor,nsensor);
    const auto mode=unpack<Routine>(rule,nr);
    require(!(mode.arm && o.isolated),"pickup needs physical grip");
    Instruments meter(settings);
    Pickup pilot(mode);
    Opposed steering(mode);
    const auto init_l=unpack<Frame>(input,ni),init_r=unpack<Frame>(other,ni);
    for(int j=0;j<n;++j) {
        Frame p=unpack<Frame>(input+j*ni,ni),r=unpack<Frame>(other+j*ni,ni);
        Motion trajectory=unpack<Motion>(path+j*nm,nm);
        pilot.frame(j,p,r,trajectory);
        steering.steer(p,r,left.control,right.control);
        if(o.translation) {
            require(!p.external && !r.external &&
                p.surface==init_l.surface && r.surface==init_r.surface,"free block needs fixed thickness");
        }
        p.surface+=object.midpoint();
        r.surface-=object.midpoint();
        const double transient=pilot.allowance(j);
        Trace l=left.step(p,transient),h=right.step(r,transient);
        auto state=object.move(trajectory,l.actual,h.actual,l.work+h.work);
        state.active_speed=transient;
        steering.report(state);
        steering.receive(l,h,cl,cr);
        if(mode.arm) {
            pilot.report(state);
            pilot.receive(meter.observe(j+1,state,l.corrected,h.corrected));
        }
        store(l,no,output+j*no);
        store(h,no,output+(n+j)*no);
        double* dst=capture+j*nq;
        std::memcpy(dst,&state,sizeof(state));
        for(int i=0;i<nq;++i) require(std::isfinite(dst[i]),"nonfinite block state");
    }
}
} // namespace touch

extern "C" int grasp(int nw,const double* world,int nc,const double* loop,
        int nt,const double* maps,int n,int ni,const double* input,int no,double* output,
        int ns,const double* skin,int nb,const double* body,int nm,const double* path,
        int nsensor,const double* sensor,int nr,const double* rule,
        int nq,double* capture,char* reason,unsigned limit) {
    try {
        touch::assembly(nw,world,nc,loop,nt,maps,n,ni,input,no,output,ns,skin,
                        nb,body,nm,path,nsensor,sensor,nr,rule,nq,capture);
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(reason,limit,"%s",e.what());
        return 1;
    }
}
