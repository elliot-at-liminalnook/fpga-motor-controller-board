// Offline only. One closed loop in a single thread. API transfers only
// contiguous doubles, with independent size and finite-value checks.
#include "physics.hpp"
#include <cstdio>

namespace touch {
template<class T> T unpack(const double* data, int count) {
    static_assert(std::is_trivially_copyable<T>::value);
    require(count==int(sizeof(T)/sizeof(double)), "input schema mismatch");
    for(int i=0;i<count;++i) require(std::isfinite(data[i]),"invalid input");
    T result;
    std::memcpy(&result,data,sizeof(result));
    return result;
}

void run(const World& w, const Loop& c, int n, int ni, const double* stimuli,
         int no, double* results, Map magnet, Map potential, Map learned) {
    check(w,c);
    require(no==int(sizeof(Trace)/sizeof(double)), "output schema mismatch");
    require(n>0 && n<=10000000, "trial duration");
    Plant p(w,c,magnet,potential);
    Encoder encoder(w);
    CurrentSense adc(w,c,p.i,p.h);
    PadSense pad(w,c);
    Feedback control(c,learned);
    CurrentControl inner(c);
    double was_surface=0.;
    unsigned stopped=0;
    for(int j=0;j<n;++j) {
        Frame u=unpack<Frame>(stimuli+j*ni,ni);
        require(abs(u.target)<1.e5 && abs(u.current)<1000.
             && u.supply>=0. && u.supply<5. && abs(u.external)<1.e5, "test command");
        if(!j) p.baseline=p.energy(u.surface);
        else if(was_surface!=u.surface) p.work+=p.energy(was_surface)-p.energy(u.surface);
        was_surface=u.surface;

        // Read prior deliveries before any physics for this interval.
        double angle=encoder.read(j,p.angle());
        double sensed=pad.value;
        double amps=control.apply(u.target,angle,sensed,pad.samples>0)+u.current;
        require(std::isfinite(amps) && abs(amps)<2000., "current request");
        Drive drive{};
        if(!p.ideal) drive=inner.execute(inner.prepare(adc,j,amps,control.orientation));
        control.previous_q = p.ideal ? control.current : drive.q;
        stopped |= drive.stop;
        double bus=w.bus*u.supply;
        Vector voltage=Vector::neutral(drive.pwm[0],drive.pwm[1],drive.pwm[2])*bus;
        // A digital stop withdraws the simulated command. This averaged
        // model uses zero line voltage on trip. Post-trip traces do not
        // predict the behavior of an open bridge or sliding load.
        int steps=int(c.samples*w.refine);
        p.largest=0.;
        if(p.edges.active) p.edges.begin(drive);
        double peak=0., mean=0., charge=0., joint=0., dry=0., stopped_time=0.;
        for(int k=0;k<steps;++k) {
            p.advance(voltage,bus,clamp(amps,-c.cap,c.cap),u.surface,u.external,
                      adc,k%int(w.refine),k);
            double t=j*dt+(k+1)*p.h;
            double reading=w.sense_link ? p.joint.transfer : p.actual+w.tip_mass*p.joint.acceleration;
            pad.clock(t,p.h,reading,u.fault);
            joint+=p.joint.transfer;
            dry+=p.joint.friction;
            stopped_time+=p.joint.stick;
            mean+=p.actual;
            peak=max(peak,p.actual);
            charge+=p.q;
        }
        Trace y{};
        if(p.edges.active) {
            const auto& e=p.edges;
            e.verify();
            y.close_samples=e.near;
            y.edge_margin_ns=e.closest*1.e9;
            y.charge_J=e.charge;
            y.diode_J=e.diode;
            y.field_J=e.motor.field();
            y.current_pp=e.high-e.low;
        }
        y.request=u.target; y.estimated=control.est; y.sensed=sensed;
        y.actual=mean/steps; y.peak=peak;
        y.finger=p.joint.y; y.speed=p.joint.u; y.joint=joint/steps;
        y.resistance=dry/steps; y.drag_J=p.joint.dissipated; y.stuck=stopped_time/steps;
        y.x=p.x; y.v=p.v; y.theta=p.angle(); y.encoder=angle;
        y.indicated=control.orientation; y.magnet=p.magnetic;
        y.trim=control.trim; y.amps=amps; y.q=charge/steps;
        y.q_adc=drive.q; y.d_adc=drive.d;
        y.pu=drive.pwm[0]; y.pv=drive.pwm[1]; y.pw=drive.pwm[2];
        y.max_amp=p.largest; y.heat=p.heat; y.source=p.dc; y.work=p.work;
        y.energy=p.energy(u.surface)-p.baseline; y.loss=p.loss;
        y.velocity=control.velocity; y.braking=control.braking; y.memory=control.memory;
        y.digital=stopped; y.over=pad.overload; y.witness=pad.samples;
        double* dst=results+j*no;
        std::memcpy(dst,&y,sizeof(y));
        for(int k=0;k<no;++k) require(std::isfinite(dst[k]),"nonfinite state");
        require(abs(p.x)<5. && abs(p.v)<1000. && p.largest<1000., "divergent state");
    }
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
