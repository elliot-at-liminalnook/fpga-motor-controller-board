// Isolated excitation on a mechanically supported machine. Offline only.
// The plant returns raw analog observations and a disjoint scoring ledger.
#include "coil.hpp"
#include <cstring>

namespace excite {
using namespace field;
struct Job {
    double q_H,u_H,knee_A,remaining,pairs,K,ohm[3],phase,speed;
    double bus,command,mask,rise_delay,rise,fall_delay,gap,cap,curve,clamp;
    double lead,lp,tau,limit,mesh,on_delta,coarse;
};
struct Metric {
    double peak,reaction,heat,magnetic,shaft,balance,source,travel,highest_I;
    double crossing[3],area[3],down[3];
    double dominant;
};

struct Probe {
    Coil coil;
    Filter filter;
    const Job &a;
    Metric &metric;
    int mask;
    double dt,clock=0., bus;
    Phases old{};
    explicit Probe(const Job &j0,Metric &stats) :
        coil{{j0.q_H,j0.remaining,j0.knee_A},{j0.u_H,j0.remaining,j0.knee_A},
             j0.pairs,j0.K,{j0.ohm[0],j0.ohm[1],j0.ohm[2]},rot(j0.phase)},
        filter{j0.lead,j0.lp,j0.tau},a(j0),metric(stats),mask(int(a.mask)),
        dt(.024*std::min(a.q_H,a.u_H)*a.remaining/
           (a.mesh*(*std::max_element(coil.R.begin(),coil.R.end())+std::max(0.,a.on_delta)))),bus(a.bus) {
        coil.validate();
        filter.check();
        need(bus>1. && bus<=100 && mask>0 && mask<7 && mask==a.mask &&
             a.command>0. && a.command<=.02 && a.mesh>=1 && a.mesh<=32 &&
             a.rise_delay>=0 && a.rise>=0 && a.fall_delay>=0 && a.fall_delay<=1.e-5 &&
             a.command+a.fall_delay>a.rise_delay+a.rise &&
             a.gap>=0. && a.gap<=1.e-6 && a.cap>0. && a.curve>=0 && a.curve<=.8 &&
             a.limit>0 && a.limit<=400 && a.clamp>=0 && a.clamp<=bus &&
             dt>=1.e-12 && coil.R[0]+a.on_delta>0. &&
             coil.R[1]+a.on_delta>0. && coil.R[2]+a.on_delta>0.,"pulse profile");
    }
    bool active(int k) const {return mask & (1<<k);}
    void push(double h,const Phases &v) {
        coil.step(h,v,a.speed);
        auto sample=coil.phase();
        filter.step(old,sample,h);
        old=sample;clock+=h;
        for(int k=0;k<3;++k)metric.area[k]+=h*v[k]/bus;
    }
    bool dwell(double duration,const Phases &v) {
        if(duration<=1.e-16)return true;
        // An L/R time step does not resolve crossing the saturation knee
        // under a strong pulse. Retain that first mesh for counterexamples.
        double spacing=dt;
        if(!a.coarse) {
            double electrical=std::min(a.q_H,a.u_H)*a.remaining;
            double drive=std::abs(switched::space(v));
            if(drive>0.) {
                spacing=std::min(dt*.15,.03*a.knee_A*electrical/(a.mesh*drive));
            } else if(clock<=a.command+20.e-6) {
                spacing=.2*dt;
            }
        }
        need(duration/spacing<1.e6,"interval too long");
        int n=std::max(1,int(std::ceil(duration/spacing)));
        for(int k=0;k<n;++k) {
            push(duration/n,v);
            if(coil.high_A>a.limit)return false;
        }
        return true;
    }
    // Normalized charge increases monotonically with voltage. For a full
    // excursion the pair moves cap*bus coulombs. Symmetric curvature tests
    // the difference between midpoint timing and area under the excursion.
    double voltage(double charge) const {
        if(charge<=0.)return bus*charge/(1.+2.*a.curve);
        if(charge>=1.)return bus*(1.+(charge-1.)/(1.+2.*a.curve));
        if(!a.curve)return bus*charge;
        double y=charge-.5;
        // Newton from outside the convex half, retaining the physical root.
        double x=y<0.?-.5:.5;
        for(int n=0;n<9;++n) {
            double v=x*x*a.curve;
            double d=(x*(1.-a.curve+4*v)-y)/(1.-a.curve+12*v);
            x-=d;
            if(std::abs(d)<1.e-14)break;
        }
        return bus*(x+.5);
    }
    bool pulse() {
        if(!dwell(a.rise_delay,{}))return false;
        Phases drive{};
        if(a.rise>0.) {
            int steps=int(a.mesh*10);
            for(int i=0;i<steps;++i) {
                for(int k=0;k<3;++k)if(active(k))drive[k]=bus*(i+.5)/steps;
                push(a.rise/steps,drive);
            }
        }
        for(int k=0;k<3;++k)if(active(k)) {
            drive[k]=bus;
            coil.R[k]=a.ohm[k]+a.on_delta;
        }
        const double end=a.command+a.fall_delay;
        if(!dwell(end-clock,drive))return false;
        for(int k=0;k<3;++k)coil.R[k]=a.ohm[k];
        // Both switches in every high leg release. Current moves the pole
        // until a reverse path clamps it, or the return switch takes over.
        Phases charge={1.,1.,1.};
        if(a.gap>0.) {
            int n=std::max(1,int(std::ceil(a.gap*a.mesh/.5e-9)));
            double h=a.gap/n;
            double clip=(1.+2.*a.curve)*a.clamp/bus;
            for(int l=0;l<n;++l) {
                auto prior=old;
                for(int k=0;k<3;++k)if(active(k)) {
                    double guess=charge[k]-prior[k]*h*.5/(bus*a.cap);
                    drive[k]=voltage(std::clamp(guess,-clip,1.+clip));
                }
                double start=clock;
                push(h,drive);
                for(int k=0;k<3;++k)if(active(k)) {
                    double x=charge[k];
                    double y=x-(prior[k]+old[k])*h*.5/(bus*a.cap);
                    if(x>=.5 && y<.5 && metric.crossing[k]==0.)
                        metric.crossing[k]=start+h*(x-.5)/(x-y);
                    charge[k]=std::clamp(y,-clip,1.+clip);
                    metric.down[k]+=h*drive[k]/bus;
                }
                if(coil.high_A>a.limit)return false;
            }
        }
        for(int k=0;k<3;++k)if(active(k) && metric.crossing[k]==0.)metric.crossing[k]=clock;
        metric.dominant=coil.high_A;
        return true;
    }
    void store() {
        metric.peak=coil.high_A;
        metric.reaction=coil.high_Nm;
        const auto &f=coil.totals;
        metric.heat=f.heat;
        metric.source=f.source;
        metric.magnetic=f.energy;
        metric.shaft=f.shaft;
        metric.balance=f.balance();
        metric.travel=coil.electrical_distance/a.pairs;
        metric.highest_I=std::max({std::abs(old[0]),std::abs(old[1]),std::abs(old[2])});
    }
    int observe(const double *times,int n,double *analog,double *truth) {
        if(!pulse())return 1;
        for(int s=0;s<n;++s) {
            if(!(times[s]>=clock-1.e-14 && times[s]<=.2))return -5;
            if(!dwell(times[s]-clock,{}))return 2;
            for(int k=0;k<3;++k) {
                analog[s*3+k]=filter.y[k];
                truth[s*3+k]=old[k];
            }
        }
        return 0;
    }
};
} // namespace excite
extern "C" int excite_many(const double *vectors,int columns,int count,const double *times,int instants,
                             double *analog,double *truth,double *metrics,int width,int *codes) {
    using namespace excite;
    if(!vectors || !times || !analog || !truth || !metrics || !codes ||
       columns!=int(sizeof(Job)/sizeof(double)) || width!=int(sizeof(Metric)/sizeof(double)) ||
       count<1 || count>4096 || instants<1 || instants>8192)return -1;
    for(int k=0;k<instants;++k)if(!(times[k]>=0. && times[k]<=.2) ||
        (k && times[k]<=times[k-1]))return -2;
    try {
        for(int i=0;i<count;++i) {
            Job test{};
            Metric ledger{};
            for(int j0=0;j0<columns;++j0)
                if(!std::isfinite(vectors[i*columns+j0]))return -3;
            std::memcpy(&test,vectors+i*columns,sizeof(test));
            auto fixture=Probe(test,ledger);
            codes[i]=fixture.observe(times,instants,analog+i*instants*3,truth+i*instants*3);
            fixture.store();
            std::memcpy(metrics+i*width,&ledger,sizeof(ledger));
        }
    }catch(const std::exception&) {return -4;}
    return 0;
}
