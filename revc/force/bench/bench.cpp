// Offline only. One closed loop in a single thread. API transfers only
// contiguous doubles, with independent size and finite-value checks.
#include "grasp.hpp"

namespace touch {
void run(const World& w, const Loop& c, int n, int ni, const double* stimuli,
         int no, double* results, Map magnet, Map potential, Map learned) {
    check(w,c);
    require(no==int(sizeof(Trace)/sizeof(double)), "output schema mismatch");
    require(n>0 && n<=10000000, "trial duration");
    Axis state(w,c,magnet,potential,learned);
    for(int j=0;j<n;++j)
        store(state.step(unpack<Frame>(stimuli+j*ni,ni)),no,results+j*no);
}
} // namespace touch

extern "C" int simulate(int nw,const double* world, int nc,const double* loop,
        int n,int ni,const double* input,int no,double* output,int nt,
        const double* maps,char* reason,unsigned limit) {
    using namespace touch;
    try {
        require(nt>=512 && nt<=1048576, "table resolution");
        for(int j=0;j<3*nt;++j) require(std::isfinite(maps[j]), "table entry");
        run(unpack<World>(world,nw), unpack<Loop>(loop,nc),n,ni,input,no,output,
            {maps,nt},{maps+nt,nt},{maps+2*nt,nt});
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(reason,limit,"%s",e.what());
        return 1;
    }
}

// Independent force reference stand, disconnected from motor and contact
// dynamics. Input columns are load, real temperature change, interference
// and the delayed thermometer indication. Read prior deliveries as on Axis.
extern "C" int measure(int nw,const double* world, int nc,const double* loop,
        int n,int ni,const double* input,int no,double* output,
        char* reason,unsigned limit) {
    using namespace touch;
    try {
        World w=unpack<World>(world,nw);
        Loop c=unpack<Loop>(loop,nc);
        check(w,c);
        require(ni==4 && no==int(8+ForceFit::count) && n>0 && n<=2000000,"stand dimensions");
        PadSense pad(w,c);
        ForceFit fit(c);
        const int steps=int(c.samples*w.refine);
        const double h=dt/steps;
        for(int j=0;j<n;++j) {
            const double* u=input+j*ni;
            double* y=output+j*no;
            for(int k=0;k<ni;++k) require(std::isfinite(u[k]),"stand input");
            y[0]=pad.value;
            y[1]=fit.observe(pad.value,u[3],pad.samples>0);
            y[2]=pad.samples;
            y[3]=pad.overload;
            y[4]=pad.material.turn;
            y[5]=pad.material.creep;
            y[6]=pad.material.shape;
            y[7]=pad.material.thermal;
            std::copy(fit.features.begin(),fit.features.end(),y+8);
            for(int k=0;k<no;++k) require(std::isfinite(y[k]),"stand output");
            for(int k=0;k<steps;++k)
                pad.clock(j*dt+(k+1)*h,h,u[0],u[2],u[1]);
        }
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(reason,limit,"%s",e.what());
        return 1;
    }
}
