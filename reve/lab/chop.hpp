#pragma once
#include <cmath>
#include <stdexcept>
#include <algorithm>
/* Physical response of a current detector, invisible to the force law. */
namespace edge {
struct Trip {double threshold=0.,blank=0.,wait=0.,shared=0.;};
struct Budget {
    double cycles=0.,exposed=0.,limited=0.,removed=0.,speed_error=0.,fastest=0.;
};
inline thread_local Trip limit;
inline thread_local Budget activity;
struct Stage {
    double end=1.,emf=0.,current_error=0.;
    void start(double pulse,double period,double resistance,double inductance,
                double bus,double current,double induced){
        activity.cycles++;
        double d=std::abs(pulse),pre=.5*(1.-d),sign=std::copysign(1.,pulse);
        end=.5*(1.+d);
        emf=induced;
        current_error=-std::expm1(-resistance*period/inductance)/resistance;
        if(!d || !limit.threshold)return;
        activity.exposed++;
        if(d>=1. || period>=.000020)throw std::runtime_error("assume a new edge");
        double z=resistance*period/inductance,back=sign*emf/resistance;
        double enter=(sign*current+back)*std::exp(-pre*z)-back;
        double target=bus/resistance-back;
        if(enter<limit.threshold && (target<=limit.threshold ||
              target+(enter-target)*std::exp(-d*z)<limit.threshold))return;
        double crossing=enter>=limit.threshold?0.:
                 std::log1p((limit.threshold-enter)/(target-limit.threshold))/z;
        double stop=limit.shared?std::max(crossing+limit.wait/period,limit.blank/period):
                                 std::max(crossing,limit.blank/period)+limit.wait/period;
        if(stop<d){
            activity.limited++;
            activity.removed+=(d-stop)*period;
            end=pre+stop;
        }
    }
    void check(double actual){
        activity.speed_error=std::max(activity.speed_error,current_error*std::abs(actual-emf));
        activity.fastest=std::max(activity.fastest,std::abs(actual));
    }
};
}
extern "C" void edge_reset(double threshold,double blank,double wait,double shared){
    edge::limit={threshold,blank,wait,shared};
    edge::activity={};
}
extern "C" double edge_probe(double *p){
    edge::Stage test;
    test.start(p[0],p[1],p[2],p[3],p[4],p[5],p[6]);
    return test.end;
}
extern "C" void edge_status(double *p){
    auto a=edge::activity;
    p[0]=a.cycles;p[1]=a.exposed;p[2]=a.limited;p[3]=a.removed;
    p[4]=a.speed_error;p[5]=a.fastest;
}
