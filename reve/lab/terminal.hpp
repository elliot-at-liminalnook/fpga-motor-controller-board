#pragma once
/* Bridge-voltage time model with three free terminals during switching.
   It resolves volt-seconds and current, not a transistor's stress or gate
   waveform. Pair capacitance and clamp are lumped model parameters. */
#include "rotation.hpp"

namespace terminal {
using namespace rotation;
using rotation::Interval;
using rotation::Winding;
constexpr double timer=1./168000000.;
constexpr double carrier=2800.*timer;
constexpr double sample=carrier/25.;

struct Shape {
    double cap,curve,limit,threshold;
    double charge(double x) const {
        if(x<=0.)return (1.+2.*curve)*x;
        if(x>=1.)return 1.+(1.+2.*curve)*(x-1.);
        return x+curve*(4.*(x-.5)*(x-.5)*(x-.5)-(x-.5));
    }
    double voltage(double q) const {
        if(q<=0.)return q/(1.+2.*curve);
        if(q>=1.)return 1.+(q-1.)/(1.+2.*curve);
        if(!curve)return q;
        double y=q-.5;
        // Newton begins at the external endpoint of the convex half.
        double x=y<0.?-.5:.5;
        for(int n=0;n<10;n++) {
            double v=x*x*curve;
            double d=(x*(1.-curve+4.*v)-y)/(1.-curve+12.*v);
            x-=d;
            if(std::abs(d)<1.e-14)break;
        }
        return x+.5;
    }
    double primitive(double v) const {
        // Integral V(q) dq with V normalized to one bus voltage.
        if(v<=0.)return .5*(1.+2.*curve)*v*v;
        if(v>=1.)return .5+.5*(1.+2.*curve)*(v*v-1.);
        double t=v-.5;
        double b=t*t-.25;
        return .5*charge(v)+b*(.5*(1.-curve)+3.*curve*(t*t+.25));
    }
    double integral(double start,double finish,double raw) const {
        double a=voltage(start),b=voltage(finish);
        double denom=raw-start;
        if(std::abs(denom)<1.e-7)return .5*(a+b);
        return (primitive(b)-primitive(a)+(raw-finish)*b)/denom;
    }
    double move(double q,double A,double dt,double bus) const {
        return q-A*dt/(bus*cap);
    }
    double clamp(double q) const {
        double d=limit*(1.+2.*curve);
        return std::clamp(q,-d,1.+d);
    }
};

struct Crossings {
    double up=0.,down=0.,area=0.,moment=0.;
    unsigned changes=0;
    void watch(double before,double after,double threshold,double begin,double end) {
        if((before<threshold)==(after<threshold))return;
        double stamp=begin+(end-begin)*(threshold-before)/(after-before);
        double &field=before<threshold ? up:down;
        if(!field)field=stamp;
        ++changes;
    }
};
struct Driver {
    double cap,curve,clamp,delay,gap,ramp,skew,step;
    int slices;
    Phases trip;
    void check() const {
        need(cap>=1.e-11 && cap<1.e-7 && curve>=0. && curve<=.8 &&
            delay>=std::abs(skew) && gap>=0. && ramp>=0. &&
            delay+std::abs(skew)+gap+ramp<540.e-9 && clamp>=0. && clamp<=5. &&
            step>0. && step<=1.e-6 && slices>=1 && slices<=50,"driver profile");
        for(double d:trip)need(d>.2 && d<.8,"detector reference");
    }
};
struct Transition {
    double at;
    int k,part;
    bool high;
};
struct Node {
    // 0 held, 1 floating, 2 driven slew, normalized voltage or charge.
    int path=0;
    bool target=false;
    double v=0.,q=0.,start=0.,origin=0.;
};

struct Three {
    Driver p;
    Winding winding;
    field::Filter filter;
    Converter adc;
    double rail;

    template<class OnSample>
    Interval solve(const Point *ref,int slot,const unsigned int sent[3],Crossings (&log)[3],
                   OnSample capture) {
        Transition switches[18];
        Node leg[3];
        Shape pole{p.cap,p.curve,p.clamp/rail,.5};
        double qtrip[3];
        for(int j=0;j<3;j++) {
            need(sent[j]>=112 && sent[j]<=1288,"pulse guard");
            double offset=j==0?p.skew:(j==1?-p.skew:0.);
            qtrip[j]=pole.charge(p.trip[j]);
            for(int e=0;e<2;e++) {
                bool up=e==0;
                double open=(1400.+(up?-1.:1.)*sent[j])*timer+p.delay+(up?-.5:.5)*offset;
                switches[6*j+3*e]={open,j,1,up};
                switches[6*j+3*e+1]={open+p.gap,j,2,up};
                switches[6*j+3*e+2]={open+p.gap+p.ramp,j,0,up};
            }
        }
        // All changes at a given time precede the next interval. Preserve
        // order on one leg at zero gap/ramp for the transparent test.
        for(int i=1;i<18;++i) {
            Transition e=switches[i];
            int j=i;
            while(j && switches[j-1].at>e.at){switches[j]=switches[j-1];--j;}
            switches[j]=e;
        }
        double base=carrier*slot,now=0.;
        Phases amps=winding.currents(at(ref,base));
        int edge=0,idx=0;
        Interval stats;
        while(now<carrier-1.e-15) {
            while(edge<18 && switches[edge].at<now+1.e-15) {
                Transition e=switches[edge++];
                Node &z=leg[e.k];
                z.path=e.part;z.target=e.high;z.origin=now;
                if(e.part==1)z.q=pole.charge(z.v);
                if(e.part==2)z.start=z.v;
                if(!e.part) {
                    log[e.k].watch(z.v,double(e.high),p.trip[e.k],now,now);
                    z.v=double(e.high);
                }
            }
            double until=std::min(carrier,(idx+.5)*sample);
            if(edge<18)until=std::min(until,switches[edge].at);
            bool floating=leg[0].path==1 || leg[1].path==1 || leg[2].path==1;
            int parts=p.slices;
            if(floating)parts=std::max(parts,int(std::ceil((until-now)/p.step-1.e-10)));
            double width=(until-now)/parts;
            need(width>0. && parts<5000,"switch step");
            for(int iter=0;iter<parts;iter++) {
                Point mid=at(ref,base+(now+.5*width));
                Phases mean{},volts{};
                for(int j=0;j<3;j++) {
                    auto &z=leg[j];
                    double v=z.v;
                    if(z.path==1) {
                        double raw=pole.move(z.q,amps[j],width,rail);
                        v=pole.integral(z.q,pole.clamp(raw),raw);
                    } else if(z.path==2) {
                        double next=z.start+(double(z.target)-z.start)*
                                    std::min(1.,(now+width-z.origin)/p.ramp);
                        v=.5*(z.v+next);
                        log[j].watch(z.v,next,p.trip[j],now,now+width);
                        z.v=next;
                    }
                    mean[j]=v;volts[j]=rail*v;
                }
                if(floating) {
                    // Predict then repeat the rate with the mean phase current.
                    auto tmp=winding;
                    Interval ignore;
                    tmp.step(width,mid,volts,ignore);
                    Phases future=tmp.currents(at(ref,base+now+width));
                    for(int j=0;j<3;j++)if(leg[j].path==1) {
                        auto &z=leg[j];
                        double raw=pole.move(z.q,.5*(amps[j]+future[j]),width,rail);
                        double close=pole.clamp(raw);
                        mean[j]=pole.integral(z.q,close,raw);
                        volts[j]=rail*mean[j];
                        log[j].watch(z.q,raw,qtrip[j],now,now+width);
                        z.v=pole.voltage(close);z.q=close;
                    }
                }
                for(int j=0;j<3;j++) {
                    log[j].area+=width*mean[j];
                    log[j].moment+=(now+.5*width-.5*carrier)*width*mean[j];
                }
                winding.step(width,mid,volts,stats);
                now+=width;
                Phases after=winding.currents(at(ref,base+now));
                if(filter.first>0.)filter.step(amps,after,width);
                amps=after;
                for(double current:amps)stats.peak_A=std::max(stats.peak_A,std::abs(current));
            }
            now=until;
            if(std::abs(now-(idx+.5)*sample)<1.e-15) {
                capture(idx+25*slot,adc,filter.first>0.?filter.y:amps,amps);
                ++idx;
            }
        }
        need(edge==18 && idx==25 && std::abs(stats.time-carrier)<1.e-12,"incomplete period");
        for(auto &v:log)need(v.changes>=2u && v.down>v.up && v.area>0.,"missing crossing");
        return stats;
    }
};
} // namespace terminal
