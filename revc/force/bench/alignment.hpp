#pragma once
#include "base.hpp"

namespace touch {
// Fit a short line through already delivered mechanical angle samples.
// Predict rotor angle at the centre of the past current aperture. Nothing
// in this estimator can read the physical angle, velocity, delay or current.
struct Alignment {
    uint64_t frames=0;
    unsigned fault=0,count=0;
    int stride=1,capacity=0;
    double lead=0.,speed=0.,used=0.,prior=0.,unwrapped=0.;
    double pole=0.,position=0.,rate=0.,acceleration=0.;
    std::array<double,16> recent{};
    std::array<unsigned,4> raw{};
    explicit Alignment(const Loop& c) {
        require(whole(c.phase_points,0,16) && whole(c.phase_stride,1,4) &&
                c.phase_points!=1. && c.phase_us>=-50. && c.phase_us<=300. &&
                (c.phase_points ? (c.drive && c.smoothing==0.) :
                  (!c.phase_us && c.phase_stride==1.)), "angle fit domain");
        stride=int(c.phase_stride);
        capacity=int(c.phase_points);
        lead=c.phase_us*1.e-6;
        if(c.phase_observer) {
            require(capacity==2 && c.phase_observer>=30. &&
                    c.phase_observer<=2000.,"angle observer bandwidth");
            pole=std::exp(-tau*c.phase_observer*stride*dt);
        }
    }
    double observe(const Loop& c,double value,bool fresh) {
        if(!capacity)return used=value;
        // Retain a separate four-update speed fault on raw angles. Smoothing
        // the inputs must never make the original raw jump test disappear.
        unsigned code=unsigned(std::lround(std::remainder(c.poles*value+c.origin,tau)*
                                         (65536./tau)))&65535u;
        unsigned bank=frames&3u;
        int movement=int((code-raw[bank]+32768u)&65535u)-32768;
        if(frames>=4 && (movement>24576 || movement< -24576))fault|=1u;
        raw[bank]=code;
        int skip=int(frames%unsigned(stride));
        if(!frames)prior=unwrapped=value;
        // A new conversion can have exactly the same value. Require the
        // scheduled data-valid strobe, not movement of the encoder word.
        if(fresh!=(skip==0) || (skip && std::abs(value-prior)>1.e-10))fault|=2u;
        if(!skip) {
            double angle=std::remainder(value-prior,tau);
            // Extra numerical domain for the short fitted trajectory.
            if(std::abs(angle)>.04*stride)fault|=4u;
            unwrapped+=angle;
            prior=value;
            for(int i=capacity-1;i>0;--i)recent[i]=recent[i-1];
            recent[0]=unwrapped;
            if(count<unsigned(capacity))++count;
        }
        if(pole>0.) {
            // One position, one angular distance per sample and its change
            // per sample. Three identical closed-loop poles for constant
            // acceleration under uniform sampling. No plant inputs.
            if(!skip) {
                if(count==1)position=recent[0];
                else if(frames==unsigned(stride)) {
                    rate=recent[0]-recent[1];
                    position=recent[0];
                } else {
                    position+=rate+.5*acceleration;
                    rate+=acceleration;
                    double e=unwrapped-position;
                    position+=(1.-pole*pole*pole)*e;
                    rate+=1.5*sq(1.-pole)*(1.+pole)*e;
                    acceleration+=sq(1.-pole)*(1.-pole)*e;
                }
            }
            double a=(lead+skip*dt)/(stride*dt);
            speed=(rate+a*acceleration)/(stride*dt);
            used=position+a*(rate+.5*a*acceleration);
            ++frames;
            return used;
        }
        double sum=0.,gradient=0.;
        double midpoint=.5*(count-1.);
        for(unsigned k=0;k<count;++k) {
            sum+=recent[k];
            gradient+=(midpoint-k)*recent[k];
        }
        double period=stride*dt;
        speed=count>1?gradient*12./(period*count*(count*count-1)):0.;
        used=sum/count+speed*(midpoint*period+lead+skip*dt);
        ++frames;
        return used;
    }
};
} // namespace touch
namespace touch {
// A second correction outside the existing current function. Never read
// speed, true current, contact, the mechanical model or future targets.
struct Tracking {
    double gain=0.,decay=0.,limit=0.,trim=0.;
    int delay=0;
    std::array<double,9> past{};
    explicit Tracking(const Loop& c) {
        require(c.track_hz>=0. && c.track_hz<=750. && c.track_bound>0. &&
                c.track_bound<=.2 && c.track_ms>=.1 && c.track_ms<=250. &&
                whole(c.track_age,0,8),"tracking limits");
        if(!c.track_hz)return;
        require(c.drive==2. && !c.voltage && !c.droop && c.initial==0. &&
                c.track_bound<c.cap,"tracking conditions");
        gain=-std::expm1(-tau*dt*c.track_hz);
        decay=std::exp(-dt*1000./c.track_ms);
        limit=c.track_bound;
        delay=int(c.track_age);
    }
    double issue(const Loop& c,double target,bool clear) {
        if(!gain)return target;
        if(clear){trim=0.;past.fill(0.);}
        for(int k=delay;k>0;--k)past[k]=past[k-1];
        past[0]=clamp(target,-c.cap,c.cap);
        return clamp(past[0]+trim,-c.cap,c.cap);
    }
    void close(double measured,bool clear) {
        if(!gain)return;
        if(clear){trim=0.;past.fill(0.);return;}
        trim=clamp(decay*trim+gain*(past[delay]-measured),-limit,limit);
    }
};
} // namespace touch
