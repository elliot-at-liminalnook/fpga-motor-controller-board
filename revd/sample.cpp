// A terminal measurement sees the actual pulse, not a frame average.
#include "pulse.hpp"
namespace sam {
using study::Pulse;
using study::require;
using study::clamp;

struct Setting {
    double mode,phase,pole,previous,threshold,missing,asymmetry,modulate;
};
thread_local Setting cfg{};
struct Sensor {
    double y=0.,point=0.,frame=0.,prev=0.,leftover=0.;
    double drive(double command,double amps,double period) {
        if(cfg.threshold==0. && cfg.missing==0. && cfg.asymmetry==0.) return command;
        double x=command;
        // Optional accumulate-and-emit of subminimum DUTY, once per
        // control frame. This is a controller-side policy and uses no
        // measured current or physical drive drop.
        if(cfg.modulate) {
            x=clamp(command+leftover,-1.,1.);
            double output=std::abs(x)*period>=cfg.modulate?x:0.;
            leftover=x-output;
            x=output;
        }
        if(x==0. || std::abs(x)*period<cfg.threshold) return 0.;
        if(std::abs(x)==1.) return x;
        // Unknown dead-time loss under current reversal. Bound the
        // change by a nonnegative enabled pulse width and one period.
        double loss=cfg.missing*std::tanh((x>0.?amps:-amps)/.005);
        double width=std::abs(x)*period-loss+std::copysign(cfg.asymmetry,x);
        return std::copysign(clamp(width/period,0.,1.),x);
    }
    void step(const Pulse& p,int k,int refine,int ticks,double i,double emf,double h) {
        if(cfg.mode==0.) return;
        if(k==0) frame=0.;
        double instant=cfg.phase*refine-(k%refine),start=0.;
        auto interval=[&](double dt,double forcing) {
            if(dt<=0.) return;
            double target=forcing-emf;
            auto evolve=[&](double t) {
                double a=p.scale*t;
                double current=target+(i-target)*std::exp(-a);
                if(cfg.pole==0.) return std::pair<double,double>{current,current};
                double b=study::tau*cfg.pole*h*t;
                double tail=std::exp(-b);
                double factor=std::abs(b-a)<1.e-8?b*tail:
                               b*(std::exp(-a)-tail)/(b-a);
                return std::pair<double,double>{current,target+(y-target)*tail+(i-target)*factor};
            };
            if(instant>=start && instant<start+dt) {
                point=evolve(instant-start).second;
                frame+=point/(ticks/refine);
            }
            auto next=evolve(dt);
            i=next.first;
            y=next.second;
            start+=dt;
        };
        interval(p.a,0.);
        interval(p.d,p.H);
        interval(p.b,0.);
    }
    double convert(double exact) {
        double reading=cfg.mode==0.?exact:cfg.mode==1.?frame:point;
        double result=cfg.previous?prev:reading;
        prev=reading;
        return result;
    }
};
}

extern "C" int d_set(int count,const double* p) {
    if(count!=8) return 1;
    sam::cfg=touch::unpack<sam::Setting>(p,count);
    return 0;
}
extern "C" void d_sample(int count,const double* p,double* out) {
    sam::Sensor s;
    for(int k=0;k<count;++k,p+=5) {
        study::Pulse pulse(p[0],p[1],p[2],0,1);
        s.step(pulse,0,1,1,p[3],p[4],.0000125);
        *out++=s.convert(0.);
    }
}
#include "main.cpp"
