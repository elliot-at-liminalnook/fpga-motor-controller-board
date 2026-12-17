// Stateful duty-cycle extension. Temperatures are rises above the calibrated
// state. Positive electrical input is motoring. Regeneration remains signed.
#include "control.hpp"
namespace revd {
using namespace study;
struct Setup {
    double rw,rh,cw,ch,alpha,coupling,delay,z0,z1,drift,aging,retare,preheat;
};
struct Section {
    double count,target,gap,release,supply; // constant fixture gap, ramp to target
};
struct Result {
    double time,target,actual,estimated,low,peak,travel,min_margin,peak_A,
           heat_J,bus_J,resistance,winding_K,case_K,sensor_K,budget_J,thermal_J,
           tare,tare_count,hidden_zero,trip,amp_flag,peak_draw,peak_return,
           drift,close_mm,work_J,energy_J,loss_J;
};
double curve(double x) {return x*x*(3.-2.*x);}

void simulate(Program& p,Setup v,const double* plan,int n,int ticks,int rows,int width,double* data) {
    require(!p.r.legacy && p.r.brushed && ticks>0 && ticks<=2000,"brushed duty cycle");
    require(v.rw>0. && v.rh>0. && v.cw>.005 && v.ch>.1 && v.delay>.02 &&
        v.alpha>=0. && v.coupling>=0. && v.coupling<=1. &&
        v.aging>=0. && v.aging<.5 && whole(v.retare,0,1),"thermal parameters");
    Candidate d(p);
    auto& m=d.motor;
    double cold=m.w.r,initial=m.cushion;
    double winding=v.preheat,body=v.preheat,sensor=0.,exported=0.;
    double strain=0.,z_tare=p.law.tare;
    double signed_power=0.,net_heat=0.,air=0.,at_rest=0.,adaptations=0.,bad_zero=0.,residual=0.;
    int t=0,out=0;
    Result r{};
    double prior=0.;
    for(int j=0;j<n;++j) {
        auto a=touch::unpack<Section>(plan+j*5,5);
        require(whole(a.count,1,24000000) && a.target>=0. && a.target<=7. &&
                a.gap>0. && a.gap<.2 && a.supply>=0. && a.supply<=1.2,"duty schedule");
        int count=int(a.count);
        for(int i=0;i<count;++i,++t) {
            if(t%ticks==0) {
                r=Result{};r.low=1.e6;r.min_margin=1.e6;
            }
            if(t%20==0) {
                m.w.r=cold*(1.+v.alpha*winding);
                m.R=m.w.r+m.w.feed;
                m.step=m.h*m.R/m.w.l;
                m.rc=touch::Relax(m.step);
                m.cushion=initial*(1.-v.aging*strain);
                require(winding<250. && body<250.,"beyond thermal model");
            }
            Frame u{};
            u.supply=a.supply;u.surface=a.gap;
            u.target=prior+(a.target-prior)*curve(double(i+1)/count);
            u.withdraw=a.release;
            // Only drifted raw force goes to C. The true sensor temperature
            // and actual reaction never reach the adaptation decision.
            u.temperature=sensor;
            u.fault=v.drift*(t*dt);
            auto x=d.step(u);
            double h=x.heat-net_heat;
            double watts=(x.source-signed_power)/dt;
            net_heat=x.heat;signed_power=x.source;
            double flow=(winding-body)*dt/v.rw,ambient=body*dt/v.rh;
            winding+=(h-flow)/v.cw;
            body+=(flow-ambient)/v.ch;
            sensor+=(v.coupling*body-sensor)*dt/v.delay;
            exported+=ambient;
            strain+=((x.bridge>.5?1.:0.)-strain)*dt/(x.bridge>.5?22.:44.);
            if(a.release && i>=count-2000) {
                air+=x.sensed;
                residual=max(residual,x.actual);
                at_rest+=std::abs(x.velocity);
                if(v.retare && i==count-1 && count>=2000 && at_rest/2000.<.001 &&
                       x.encoder<.0002 && std::abs(air/2000.-z_tare)<.012) {
                    p.law.tare=air/2000.;
                    ++adaptations;
                    if(residual>.001) ++bad_zero; // score only
                }
            }
            r.actual+=x.actual/ticks;
            r.estimated+=x.estimated/ticks;
            r.low=min(r.low,x.least);
            r.peak=max(r.peak,x.peak);
            r.travel=max({r.travel,abs(x.x),abs(x.finger),abs(x.carrier)});
            r.min_margin=min(r.min_margin,x.margin);
            r.peak_A=max(r.peak_A,x.max_amp);
            r.peak_draw=max(r.peak_draw,watts);
            r.peak_return=min(r.peak_return,watts);
            r.trip=max(r.trip,x.digital);r.amp_flag=max(r.amp_flag,x.over);
            if((t+1)%ticks==0) {
                r.time=(t+1)*dt;r.target=u.target;r.heat_J=x.heat;r.bus_J=x.source;
                r.resistance=m.w.r;
                r.winding_K=winding;r.case_K=body;r.sensor_K=sensor;
                r.budget_J=p.r.heat_j-x.margin;
                r.thermal_J=x.heat-(winding-v.preheat)*v.cw-(body-v.preheat)*v.ch-exported;
                r.tare=p.law.tare;r.tare_count=adaptations;r.hidden_zero=bad_zero;
                r.drift=strain;r.close_mm=x.finger*1000.;
                r.work_J=x.work;r.loss_J=x.loss;r.energy_J=x.energy;
                require(out<rows,"trace overflow");
                emit(r,width,data+(out++)*width);
            }
        }
        prior=a.target;air=0.;at_rest=0.;residual=0.;
    }
    require(out==rows && t%ticks==0,"partial duty interval");
}
}
extern "C" int d_duty(int count,const double* f,int size,const double* maps,
            const double* setup,int dims,const double* plan,int n,int ticks,
            int rows,int width,double* data,char* why,unsigned length) {
    try {
        auto p=study::parse(count,f,size,maps);
        auto v=touch::unpack<revd::Setup>(setup,dims);
        p.r.temp0=v.z0;p.r.temp1=v.z1;
        revd::simulate(p,v,plan,n,ticks,rows,width,data);
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(why,length,"%s",e.what());return 1;
    }
}
