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
