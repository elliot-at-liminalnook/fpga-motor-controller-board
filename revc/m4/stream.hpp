#pragma once
#include "trace_cost.hpp"
#include "pairing.h"
#include "collector.hpp"
#include <deque>

// Replay events that occurred before the early service, while the later
// ADC conversions continue. Only the deliberately ideal reference may
// read a later edge. No register-level timing simulation is implied.
struct Earlier: Coupling {
    struct Transition {unsigned at,value;};
    std::deque<Transition> pending;
    Collector& capture;
    TraceCost& receiver;
    TraceCost& controller;
    Reader reader{};
    Decoded decoded{};
    unsigned frame=0,uncorrupted=0,start=0,angle=0,coarse=0,midpoint=0;
    unsigned stamp_limit=0,count_limit=0,last_conversion=0;
    unsigned expected_angle=0,overlap=0,stamp_records=0;
    bool early=false;
    std::string injection;
    TraceCost::Window acquisition{};
    Earlier(Collector& a,TraceCost& x,TraceCost& y):capture(a),receiver(x),controller(y) {}
    double acceleration=0.,elapsed=0.,initial_position=0.;
    bool imposed() const override {return acceleration==0.;}
    void motion(Circuit& c,double dt) override {
        if(!acceleration)return;
        elapsed+=dt;
        c.motor.joint.w=std::copysign(std::clamp(acceleration*(elapsed-27.*frame_s),
                                               0.,std::abs(c.speed)),c.speed);
    }
    void prepared(Circuit& c) override {
        unsigned which;
        require(bool(std::cin>>which>>injection>>stamp_limit>>count_limit>>start>>acceleration) && acceleration>=0. &&
              which<=1 && stamp_limit>=150 && count_limit>=150 &&
              stamp_limit<=240 && count_limit<=240,"timing inputs");
        early=which;
        initial_position=c.motor.joint.q;
        midpoint=unsigned(std::lround(ticks/2-c.ctrl.shift-c.ctrl.tau/tick));
        const unsigned n=c.ctrl.cfg.n;
        require(n>=3 && n<=20 && c.ctrl.feed==2 &&
             midpoint>=1500u && midpoint<=3200u,"invalid sample phase");
        // Conversion schedule uses exact integer spacing between groups.
        require(ticks%(4*n)==0 && ticks%(2*n)==0,"uneven groups");
        unsigned half_group=4u*((ticks/(4u*n)+1u)/2u);
        last_conversion=ticks-ticks/n+half_group-c.ctrl.shift;
        require(last_conversion<ticks && last_conversion>midpoint+256u,"invalid conversion");
        uncorrupted=unsigned(c.previous)&4095u;
        reader.at=61;
        edge_start(&reader.tracker,start+midpoint-ticks,uncorrupted);
    }
    void pulse(unsigned when,int count) override {
        pending.push_back({when,unsigned(count)&4095u});
    }
    void begin(Circuit&,int k) override {frame=unsigned(k);}
    void sample(Circuit& c,unsigned adc) override {
        unsigned cut=frame*ticks+midpoint;
        require(cut+256<=adc && adc==frame*ticks+last_conversion,"insufficient acquisition lead");
        CapturePacket x{};
        x.now=cut+start;
        x.early=x.now+40;x.late=x.now+64;
        x.good=1;
        x.snapshot=uncorrupted;
        x.stamp_head=x.count_head=reader.at;
        expected_angle=uncorrupted;
        stamp_records=0;
        for(auto z:pending) {
            if(z.at<=cut+52u)x.snapshot=z.value;
            if(z.at<=cut)expected_angle=z.value;
            if(z.at<=cut+stamp_limit) {
                x.stamps[x.stamp_head]=z.at+start;
                x.stamp_head=(x.stamp_head+1)&RING_MASK;
                ++stamp_records;
            }
            if(z.at<=cut+count_limit) {
                x.counts[x.count_head]=z.value;
                x.count_head=(x.count_head+1)&RING_MASK;
            }
        }
        require(stamp_records<RING_SIZE && pending.size()<RING_SIZE,"unsupported stream");
        while(!pending.empty() && pending.front().at<=cut) {
            uncorrupted=pending.front().value;
            pending.pop_front();
        }
        overlap=x.stamp_head!=x.count_head;
        // Damage the reader independently from the generated position.
        if(c.broken) {
            if(injection=="invalid")x.good=0;
            if(injection=="counter")x.snapshot^=128;
            if(injection=="separate")x.count_head=(x.stamp_head+3)&RING_MASK;
            if(injection=="stamp" && stamp_records)x.stamps[reader.at]=x.now+500u;
            if(injection=="direction" && stamp_records)x.counts[reader.at]^=64;
            if(injection=="outside")x.late+=80;
        }
        Reader reference=reader;
        Decoded compare{};
        reconstruct(&x,&reference,&compare);
        decoded={};
        auto n=capture.simulate(x,reader,decoded);
        acquisition=receiver.finish(n);
        require(!std::memcmp(&reader,&reference,sizeof(reader)) &&
                !std::memcmp(&decoded,&compare,sizeof(decoded)),"native and executed capture disagree");
        auto& in=c.ctrl.in;
        coarse=in.angle;
        angle=(reader.tracker.last_count*112u)&65535u;
        if(!reader.tracker.fault)
            require(reader.tracker.last_count==expected_angle,"position disagrees with independent count");
        if(early) {
            in.angle=angle;
            in.timed_span=decoded.velocity.span;
            in.age=decoded.velocity.age;
        }
    }
    bool report(Circuit& c,int k,double current,double peak) override {
        auto& h=c.ctrl;
        if(acceleration>0. && k+1==c.frames) {
            double duration=(c.frames-27)*frame_s;
            double ramp=std::min(duration,std::abs(c.speed)/acceleration);
            bool complete=duration>std::abs(c.speed)/acceleration;
            double target=complete?c.speed:std::copysign(ramp*acceleration,c.speed);
            double expected=initial_position+target*(duration-.5*ramp);
            bool settled=complete?c.motor.joint.w==c.speed:std::abs(c.motor.joint.w-target)<1.e-8;
            require(std::abs(c.motor.joint.q-expected)<1.e-6 && settled,
                    "imposed acceleration trajectory");
        }
        auto control=controller.finish(h.instructions);
        auto& y=decoded.velocity;
        // Hypothetical arbiter checks the deadline before enabling a
        // subsequent pulse train. Applied only in injected-delay tests.
        unsigned stall=(c.broken && injection=="blocked") ? 4800u:0u;
        unsigned end=std::max(last_conversion+256u,midpoint+256u+acquisition.busy)+control.busy+stall;
        bool kill=injection=="blocked" && end+300u>8400u;
        if(kill && h.bad<0)h.bad=k;
        if(h.bad>=0 && injection=="blocked")h.analog=true;
        std::cout<<c.name<<" "<<k<<" "<<current<<" "<<peak<<" "<<h.next.q<<" "
            <<h.next.stop<<" "<<c.active<<" "<<c.ctrl.analog<<" "<<coarse<<" "<<angle<<" "
            <<h.in.timed_span<<" "<<h.in.age<<" "<<decoded.records<<" "<<overlap<<" "
            <<decoded.ambiguous<<" "<<decoded.check<<" "<<y.status<<" "<<midpoint<<" "
            <<acquisition.instructions<<" "<<acquisition.nominal<<" "<<acquisition.busy<<" "
            <<control.instructions<<" "<<control.nominal<<" "<<control.busy<<" "<<stall<<" "<<kill
            <<" "<<h.in.request_uA<<"\n";
        return true;
    }
};
