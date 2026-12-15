#pragma once
#include "sampled.hpp"

// Two independent copies per arm. Keep the direct interval as a passive
// witness even if the executed collector supplies the active estimate.
struct LimbCapture {
    Collector chip{"collect.text"};
    TraceCost costs{chip,"collect.cost"};
    Joined input;
    bool direct=false,front=false,enforce=false;
    int first_long=-1,raw=0,during=-1,first_bad=-1,first_late=-1;
    int slack=ticks,nominal=ticks,stall=0;
    unsigned total=0,slow=0,wait=0,ok=0,faults=0,checks=0,overlap=0;
    unsigned largest=0,largest_age=0,fastest=0,service=0;

    explicit LimbCapture(TraceCost& step):input(chip,costs,step) {}

    void setup(Circuit& c,Cortex& cpu) {
        int how;
        require(bool(std::cin>>how>>enforce>>stall) && how>=0 && how<=2 &&
                stall>=0 && stall<=4800 && (!stall || enforce),"capture mode");
        direct=how==0;front=how==2;
        if(front)input.prepared(c);
        else input.Earlier::prepared(c);
        require(input.acceleration==0. && input.early,"unexpected arm fixture");
        cpu.setup(c.ctrl.cfg);
    }
    void begin(Circuit& c,int frame) {
        if(front)input.begin(c,frame);
        else input.Earlier::begin(c,frame);
    }
    void motion(Circuit& c,double dt) {
        if(front)input.motion(c,dt);
    }
    void convert(Circuit& c,unsigned index) {
        if(front)input.convert(c,index);
    }
    void sample(Circuit& c,unsigned when) {
        auto& in=c.ctrl.in;
        auto a=in.angle;
        auto t=in.timed_span;
        auto age=in.age;
        if(front)input.sample(c,when);
        else input.Earlier::sample(c,when);
        auto& v=input.decoded.velocity;
        if(unsigned(std::abs(t))>EDGE_TRACK && first_long<0) {
            first_long=int(input.frame);
            raw=t;
            during=v.status;
        }
        if(v.status==EDGE_SLOW || v.status==EDGE_WAIT) {
            require(v.span==0,"nonzero slow estimate");
            if(v.status==EDGE_SLOW)++slow;
            else ++wait;
        } else if(v.status==EDGE_OK) {
            ++ok;
            unsigned span=unsigned(std::abs(v.span));
            require(span>=EDGE_MIN && span<=EDGE_TRACK,"bad accepted speed");
            if(!fastest || span<fastest)fastest=span;
        } else {
            require(v.span==EDGE_BAD,"corrupt stream used");
            ++faults;
            if(first_bad<0)first_bad=int(input.frame);
        }
        largest_age=std::max(largest_age,v.age);
        largest=std::max(largest,input.decoded.records);
        overlap+=input.overlap;
        checks|=input.decoded.check;
        if(direct) {
            in.angle=a;
            in.timed_span=t;
            in.age=age;
        }
        ++total;
    }
    void finish(Circuit& c,const TraceCost::Window& control) {
        if(front)require(input.arrivals==input.groups,"incomplete front end");
        auto spare=[&](unsigned collect,unsigned loop){
            unsigned start=std::max(input.last_conversion+256u,input.midpoint+256u+collect);
            return ticks-int(start+loop+300u)-(c.broken?stall:0);
        };
        service=std::max(service,input.acquisition.busy);
        int left=spare(input.acquisition.busy,control.busy);
        nominal=std::min(nominal,spare(input.acquisition.nominal,control.nominal));
        slack=std::min(slack,left);
        if(left<0) {
            if(first_late<0)first_late=int(input.frame);
            // A separate modeled deadline veto inhibits the next interval.
            // Never turn the stalling CPU into the independent authority.
            if(enforce)c.ctrl.analog=true;
        }
    }
    void record(std::ostream& out) const {
        auto& s=input.sense;
        unsigned active=0,captured=0,inside=0,holds=0,dropped=0;
        double peak=0.,error=0.;
        if(front) {
            for(auto& ch:s.channel) {
                captured+=ch.captured;
                inside+=ch.inside;
                holds+=ch.present;
                dropped+=ch.suppressed;
                peak=std::max(peak,ch.peak);
                error=std::max(error,ch.max_step);
            }
            active=s.high;
            require(captured==total*input.groups*3u &&
                    s.backup[0].captured+s.backup[1].captured==2u*total*input.groups,
                    "failed analog count");
        }
        out<<" "<<total<<" "<<first_long<<" "<<raw<<" "<<during<<" "<<first_bad
           <<" "<<wait<<" "<<slow<<" "<<ok<<" "<<faults<<" "<<checks<<" "<<largest
           <<" "<<overlap<<" "<<largest_age<<" "<<fastest<<" "<<service<<" "<<input.midpoint
           <<" "<<input.last_conversion<<" "<<nominal<<" "<<slack<<" "<<first_late
           <<" "<<active<<" "<<captured<<" "<<inside<<" "<<holds<<" "<<dropped
           <<" "<<s.extra<<" "<<s.hall_extra<<" "<<peak<<" "<<error;
    }
};
