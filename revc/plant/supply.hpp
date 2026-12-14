#pragma once
#include <cmath>
#include <algorithm>
#include <stdexcept>

namespace supply {
// Port into a drive. Feed and bulk currents positive toward the rail.
// A hard feed opening transfers line inductive energy to an explicitly
// separate, unverified interrupter. Report this demand even on a clean stop.
struct Rail {
    double source=33.6, R=.02, L=.65e-6, C=20.e-6, bulk=940.e-6, Rb=.005, Lb=5.e-9;
    double voltage=0.,stored=0.,feed=0.,ib=0.;
    bool connected=true;
    double g=0.,loss=0.,bulk_loss=0.,sink=0.,port=0.,battery=0.,interruption=0.;
    double bulk_i2=0.,feed_i2=0.,delta_port=0.;
    double peak=0.,low=0.,Ib=0.,If=0.;
    double energy() const {
        return .5*(C*voltage*voltage+bulk*stored*stored+Lb*ib*ib+L*feed*feed);
    }
    double error(double start) const {
        return energy()-start+loss+bulk_loss+interruption+sink+port-battery;
    }
    void prepare() {
        if(!(C>0 && bulk>0 && L>0 && Lb>0 && source>0 && R>=0 && Rb>=0))
            throw std::logic_error("Supply data");
        peak=low=voltage=stored=source;
    }
    void open() {
        if(!connected) return;
        interruption+=.5*L*feed*feed;
        connected=false;
        feed=0.;
    }
    void advance(double amps,double dt) {
        // Implicit midpoint. Eliminate two series RL arms to solve their
        // common voltage. Integrate charge, current and work consistently.
        if(!(dt>0 && g>=0)) throw std::logic_error("Rail time");
        double h=dt*.5;
        double af=connected?1./(L/h+R):0.,ab=1./(Lb/h+Rb+h/bulk);
        double emf=(source+L/h*feed)*af;
        double emb=(stored+Lb/h*ib)*ab;
        double v=(voltage*C/h+emf+emb-amps)/(C/h+g+af+ab);
        double f=emf-af*v,b=emb-ab*v;
        port+=v*amps*dt;
        // The external plant sampled voltage at the beginning of this step.
        delta_port+=(v-voltage)*amps*dt;
        feed_i2+=f*f*dt;
        bulk_i2+=b*b*dt;
        loss+=R*f*f*dt;
        bulk_loss+=Rb*b*b*dt;
        sink+=g*v*v*dt;
        battery+=source*f*dt;
        stored-=b*dt/bulk;
        feed+=(source-v-R*f)*(connected?dt/L:0.);
        ib=2.*b-ib;
        voltage=2.*v-voltage;
        peak=std::max(peak,voltage);
        low=std::min(low,voltage);
        Ib=std::max(Ib,std::abs(ib));
        If=std::max(If,std::abs(feed));
        if(!std::isfinite(voltage+feed+ib+stored)) throw std::logic_error("Rail solution");
    }
};
struct Guard {
    double sense=33.6,tau=.5e-6,top=38.,bottom=20.,start=35.,end=34.;
    double latency=5.e-6,switch_time=3.e-6;
    bool veto=true,latch=false,burning=false;
    double at=-1.,due=-1.,change=-1.,reason=0.;
    unsigned pulses=0;
    void advance(double volts,double now,double dt) {
        sense+=(volts-sense)*(-std::expm1(-dt/tau));
        if(!latch && at<0 && (sense>top || sense<bottom)) {
            at=now;
            reason=sense>top?1.:-1.;
            due=at+latency;
        }
        if(veto && at>=0 && now>=due) latch=true;
        if(burning?sense<=end:sense>=start) {
            if(change<0) change=now+switch_time;
            if(now>=change) {
                change=-1.;
                burning=!burning;
                if(burning) ++pulses;
            }
        } else change=-1.;
    }
};
// Distinct from voltage and the motor FPGA. The remote contact can
// remain closed after an unobserved cable break. The sink transducer can
// detect a missing or stuck current when that leg is exercised.
struct Health {
    bool use_contact=false, use_monitor=false, failed_sensor=false;
    double response=20.e-6,minimum=1.5;
    double since=-1.,observed=-1.,right_limit=0.,on=0.,last=0.;
    int cause=0;
    void advance(double now,bool contact,bool requested,double current) {
        if(cause) return;
        if(current>minimum && !failed_sensor) on+=now-last;
        last=now;
        if(use_contact && !contact) cause=1;
        else if(right_limit>0. && on>=right_limit) cause=4;
        if(use_monitor) {
            bool real=!failed_sensor && current>minimum;
            if(requested==real) since=-1.;
            else {
                if(since<0.) since=now;
                if(now-since>=response) cause=real?2:3;
            }
        }
        if(cause) observed=now;
    }
};
} // namespace supply
