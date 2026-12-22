// Test-bench only. Preserve the active state in SI units at every possible
// cutoff. Only the time chosen by the independent light/shaft comparison
// selects the state. None of these values enters the detector.
namespace rack_stop {
using namespace land;
struct Event {
    heave::Start u;
    Toe shoe;
    double energy,line,high;
};
inline thread_local Event history[8000];
inline thread_local rotary::Motor rotor{};
inline thread_local Rig plant{};
inline thread_local int length;
inline thread_local double cap,esr;
inline void store(int i,const Three &p,const rotary::Axis &axis,const feed::Local &s) {
    if(i==0){
        length=0;
        rotor=axis.rotor;
        plant=p.r;
        cap=s.c.cap;
        esr=s.c.esr;
    }
    rotary::need(i==length && i<8000,"event sequence");
    const auto &w=axis.system->core.bridge.winding;
    const auto &x=p.x;
    history[length++]={{x.body,x.foot,x.up,x.down,w.state.real(),w.state.imag(),
           s.m.cap,w.R,w.Lq,w.Lu,p.plate,p.speed},pad,p.energy(),s.m.amp,w.field()};
}
extern "C" int follow(int cut,int delay,double stiffness,double damping,int refine,
                     double *series,int fields,int *stop,double *summary,int size){
    if(cut<1 || cut>length || cut>=8000 || fields*sizeof(double)!=sizeof(heave::Series)
       || size!=12 || refine<1 || refine>4)return -2;
    auto &source=history[cut-1];
    pad=source.shoe;
    try{
        auto &u=source.u;
        heave::Design d{double(delay),0.,stiffness,damping,cap,esr,.9,.005,200.*refine,2.*refine};
        auto count=heave::run(rotor,plant,d,u,cut,8000-cut,series,stop);
        double reference[]={source.energy,source.high,source.line,u.volts,cap,esr,plant.mass,
            pad.deepest,pad.longest,pad.balance,pad.check_force,pad.strain};
        std::memcpy(summary,reference,sizeof(reference));
        return count;
    }catch(const std::exception &e){
        std::fprintf(stderr,"leg continuation %s\n",e.what());
        return -1;
    }
}
}
