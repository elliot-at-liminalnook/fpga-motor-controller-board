#pragma once
#include <cmath>
#include <algorithm>
#include <stdexcept>

// Magnitudes in A equivalent, times ns. Hall output is followed by an
// optional RC. The nuisance and late checks use opposite error endpoints.
namespace hall {
struct Response {
    double sensor,filter;
    double rise,post,transfer;
    double h;
    Response(double a,double b,double dt):sensor(a),filter(b),h(dt) {
        if(!(a>0 && b>=0 && dt>0)) throw std::logic_error("filter values");
        rise=-std::expm1(-h/a);
        post=b ? -std::expm1(-h/b):1.;
        transfer=b==a ? h/a*(1.-rise) : a/(a-b)*(post-rise);
    }
};

struct Sample {
    double i=0.,x=0.,y=0.;
    void add(const Response& r,double end) {
        const double k=(end-i)/r.h;
        if(r.filter>0.)
            y+=(i-y)*r.post+k*(r.h-(r.sensor+r.filter)*r.post)
               +(x-i+k*r.sensor)*r.transfer;
        x+=(i-x)*r.rise+k*(r.h-r.sensor*r.rise);
        if(!r.filter) y=x;
        i=end;
    }
};

// Worst sign per event. The pulse starts at the estimated mid-rail
// crossing. Repeated crossings add. No minimum dwell time is assumed.
struct Pulse {
    double left[8]{},y=0.;
    int n=0;
    bool high=false;
    unsigned count=0;
    void step(double h,double filter,double width,bool next,double at) {
        if(high!=next) {
            if(n==8 || at<0 || at>h || !(width>0)) throw std::logic_error("pulse overlap");
            count++;
            high=next;
            left[n++]=width+at;
        } else if(!n && y==0.) return;
        if(filter>0.) y*=std::exp(-h/filter);
        else y=0.;
        int j=0;
        for(int p=0;p<n;p++) {
            double start=left[p]-width;
            double finish=std::min(h,left[p]);
            if(!filter) y+=left[p]>h;
            else {
                double length=finish-std::max(0.,start);
                if(length>0)
                    y+=std::exp(-(h-finish)/filter)*(-std::expm1(-length/filter));
            }
            if(left[p]>h) left[j++]=left[p]-h;
        }
        n=j;
        if(y<1.e-12) y=0.;
    }
};

struct Contact {
    Sample signature;
    Pulse edge;
    double pole=0.,duration=0.;
    bool above=false;
    void update(const Response& r,double amps,double volts,double bus,double width) {
        const double middle=.5*bus;
        bool next=volts>=middle;
        double at=next==edge.high?0.:r.h*std::clamp((middle-pole)/(volts-pole),0.,1.);
        edge.step(r.h,r.filter,width,next,at);
        signature.add(r,amps);
        pole=volts;
    }
    // Require both endpoints beyond overdrive before counting an
    // interval. The late bound admits no credit for a short pulse.
    bool sustained(double signal,double trip,double h,double wait) {
        bool over=signal>=trip;
        duration=over && above ? duration+h : 0.;
        above=over;
        return duration>=wait;
    }
};

struct Config {
    double tau,post,spike,width,reference,gain,loss,overdrive,prop,disable,threshold;
    bool missing=false;
    void validate() const {
        if(!(tau>0 && post>=0 && spike>=0 && width>0 && reference>=0 && reference<1
           && gain>=0 && gain<1 && loss>=0 && overdrive>=0 && prop>0 && disable>=0 && threshold>0))
            throw std::logic_error("bad trip configuration");
    }
    double early(double sensed,double envelope) const {
        return ((1.+gain)*std::abs(sensed)+loss+spike*envelope)/(1.-reference);
    }
    double late(double sensed,double envelope) const {
        return (1.-gain)*std::abs(sensed)-loss-spike*envelope-overdrive;
    }
};
}
