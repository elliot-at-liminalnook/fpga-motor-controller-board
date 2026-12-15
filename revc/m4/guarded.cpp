// Run an additional angle check ahead of the unchanged current calculation.
#include "accel_fixture.hpp"
#include "trace_cost.hpp"
#include "angle_guard.h"

struct Challenge:Reversal {
    Collector& check;
    TraceCost& check_cost;
    TraceCost& current_cost;
    Challenge(Collector& captures,Collector& extra,TraceCost& timing,TraceCost& original)
      :Reversal(captures),check(extra),check_cost(timing),current_cost(original) {}
    AngleState state{};
    AnglePacket packet{};
    AngleResult answer{};
    TraceCost::Window test_cost{};
    unsigned policy=0,block=0,aligned=0,reference=0,lag1=0,lag2=0;
    int offset=0;
    unsigned anchor=0,previous=0,coarse_at_start=0,real=0;
    double skew=0.,bias=0.,jitter=0.;
    std::string event;

    void prepared(Circuit& c) override {
        Reversal::prepared(c);
        require(bool(std::cin>>policy>>block>>event>>skew>>bias>>jitter>>offset>>aligned)
              && policy>0 && policy<4 && block<2 && aligned<2
              && c.ctrl.feed==1 && bits>=16 && std::abs(skew)<=250.
              && std::abs(jitter)<=10. && std::abs(bias)<.1,"guard configuration");
    }
    static unsigned sensed(const Circuit& c) {
        auto& s=static_cast<Challenge&>(*c.coupling);
        unsigned v=Reversal::capture(c);
        unsigned before=s.updates-1;
        const double speed=c.motor.omega();
        // Constant angular calibration error plus a local time offset.
        // Motion is linearized over that offset. Cross-frame delay uses
        // actual past samples below, never a future rotor reading.
        double ref=c.motor.theta()+s.bias+s.skew*1.e-6*speed;
        unsigned counter=unsigned(std::lround(ref*4096./tau))&4095u;
        s.reference=counter;
        if(before && s.aligned && s.pipeline)s.reference=s.pipeline==1?s.lag1:s.lag2;
        s.lag2=before?s.lag1:counter;
        s.lag1=counter;
        s.real=v;
        double jitter=s.jitter*((before&1)?1.:-1.)*1.e-6;
        v=(v+unsigned(std::lround(jitter*speed*7.*65536./tau)))&65535u;
        if(s.event=="startup" || s.event=="common_start") {
            v=(v+unsigned(s.offset))&65535u;
            if(s.event=="common_start")
                s.reference=(s.reference+unsigned(std::lround(s.offset/112.)))&4095u;
        }
        if(before+1==unsigned(c.origin)) {
            s.anchor=v;
            s.coarse_at_start=s.reference;
        }
        if(c.broken) {
            unsigned n=before-unsigned(c.origin)+1;
            if(s.event=="reverse")v=(2*s.anchor-v)&65535u;
            if(s.event=="step")v=(v+unsigned(s.offset))&65535u;
            if(s.event=="impulse" && n==1)v=(v+unsigned(s.offset))&65535u;
            if(s.event=="drift")v=(v+n*unsigned(s.offset))&65535u;
            if(s.event=="both_frozen") {
                v=s.anchor;s.reference=s.coarse_at_start;
            }
            if(s.event=="reference")s.reference=s.coarse_at_start;
        }
        s.previous=v;
        return v;
    }
    void sample(Circuit& c,unsigned timestamp) override {
        Reversal::sample(c,timestamp);
        auto& m=c.ctrl.in;
        packet={m.angle,reference,m.sequence,timestamp,(policy&2u)?3u:1u,policy};
        if(c.broken) {
            if(event=="sequence")--packet.sequence;
            if(event=="clock")--packet.clock;
            if(event=="stale")packet.good&=~1u;
            if(event=="other_invalid")packet.good&=~2u;
        }
        AngleState copy=state;
        AngleResult expected{};
        angle_check(&packet,&copy,&expected);
        unsigned cost=check.simulate(packet,state,answer);
        test_cost=check_cost.finish(cost);
        require(!std::memcmp(&expected,&answer,sizeof(expected)) &&
           !std::memcmp(&state,&copy,sizeof(copy)),"emulated guard result");
        if(block && answer.stop)m.enable=0;
    }
    bool report(Circuit& c,int k,double q,double high) override {
        require(calls==unsigned(k)+1 && updates==calls && packet.angle==previous,"capture count");
        auto time=current_cost.finish(c.ctrl.instructions);
        std::cout<<c.name<<" "<<k<<" "<<q<<" "<<high<<" "<<c.ctrl.next.stop<<" "
             <<c.ctrl.analog<<" "<<c.active<<" "<<real<<" "<<packet.angle<<" "<<packet.reference
             <<" "<<packet.sequence<<" "<<packet.clock<<" "<<packet.good
             <<" "<<answer.stop<<" "<<answer.movement<<" "<<answer.change
             <<" "<<answer.separation<<" "<<test_cost.instructions<<" "<<test_cost.nominal
             <<" "<<test_cost.busy<<" "<<time.instructions<<" "<<time.nominal<<" "<<time.busy
             <<" "<<c.ctrl.in.enable<<" "<<c.motor.joint.w<<" "<<c.ctrl.in.request_uA<<"\n";
        return true;
    }
};

int main() {
    Cortex cpu("function.text");
    Collector receiver("collect.text"),observer("guard.text");
    TraceCost check_cost(observer,"guard.cost"),control_cost(cpu,"step.cost");
    std::cout<<std::setprecision(12);
    unsigned n,count;
    std::string name,label;
    require(bool(std::cin>>n>>label>>count) && n==1 && label=="warm","hot curve");
    Curves table;
    table.read(count);
    while(std::cin>>name) {
        Circuit rig;
        rig.name=name;
        Challenge exercise(receiver,observer,check_cost,control_cost);
        rig.coupling=&exercise;
        run_reduced(rig,cpu,table,false,Challenge::sensed);
    }
}
