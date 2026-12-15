// Sample the imposed rotating shaft at an independent cadence. The
// readhead's velocity estimation is a hypothesis. It is not a vendor model.
#include "accel_fixture.hpp"
#include "trace_cost.hpp"
#include "readhead.h"

struct ReadFixture:Reversal {
    Collector& check;
    TraceCost& check_time;
    TraceCost& step_time;
    ReadFixture(Collector& capture,Collector& guard,TraceCost& a,TraceCost& b)
       :Reversal(capture),check(guard),check_time(a),step_time(b) {}
    CurveState state{};
    ReadPacket packet{};
    ReadAnswer answer{};
    TraceCost::Window profile{};
    static constexpr double sample_time=1./18000.;
    double start=0.,age=0.,last_time=0.,next_time=0.,recent=0.,prior=0.,residual=0.;
    double field=0.,ideal=0.;
    unsigned model=0,readings=0,latched=0,transmitted=0,reported=0,status=0,ref=0;
    unsigned prev=0;
    uint64_t mask=0;
    std::string type;

    void prepared(Circuit& c) override {
        Reversal::prepared(c);
        require(bool(std::cin>>model>>start>>residual>>type>>mask)
                && model<=3 && start>=0. && start<1. && residual>=0. && residual<=10.
                && bits==18 && c.ctrl.feed==1 && !pipeline && mask<(1ull<<48),"BiSS setup");
        last_time=(start-1.)*sample_time;
        next_time=start*sample_time;
        recent=prior=shaft_counts(c.motor.theta());
    }

    double shaft_counts(double t) {
        double counts=(t+eccentric*std::sin(t)+ripple*std::sin(16.*t))*262144./tau;
        return model==3?counts:std::round(counts);
    }
    void motion(Circuit& c,double dt) override {
        Reversal::motion(c,dt);
        if(now+1.e-14>=next_time) {
            // Interpolate only within the integration step that just ended.
            double before=std::max(0.,now-next_time);
            require(before>=-1.e-14 && before<=dt+1.e-13,"missing head sample");
            prior=recent;
            recent=shaft_counts(c.motor.theta()-before*c.motor.omega());
            ++readings;
            last_time=next_time;
            next_time=(start+readings)*sample_time;
        }
    }
    static unsigned sensed(const Circuit& c) {
        auto& s=static_cast<ReadFixture&>(*c.coupling);
        ++s.updates;
        double at=c.motor.theta();
        s.ideal=at*65536.*7./tau;
        s.ref=unsigned(std::lround(at*4096./tau))&4095u;
        s.age=s.now-s.last_time;
        s.latched=s.readings;
        s.field=s.model?s.recent:s.shaft_counts(at);
        if(s.model>=2)
            s.field+=(s.recent-s.prior)*(s.age-s.residual*1.e-6)/sample_time;
        unsigned raw=unsigned(std::lround(s.field))&262143u;
        s.reported=raw;
        s.status=3u;
        bool corrupt=c.broken && s.type=="bits" && s.frame==unsigned(c.origin);
        if(c.broken) {
            if(s.type=="freeze")raw=s.prev;
            if(s.type=="error")s.status=1u;
            if(s.type=="warn")s.status=2u;
            if(s.type=="reverse")raw=(0u-raw)&262143u;
        }
        if(s.type=="both") {raw^=131072u;s.ref^=2048u;}
        s.prev=raw;
        s.transmitted=raw;
        // Independent long division. CRC includes the two status bits.
        unsigned message=(raw<<2)|s.status;
        unsigned check=message<<6;
        for(int k=25;k>=6;--k)if(check&(1u<<k))check^=0x43u<<(k-6);
        uint64_t value=(0xc001ull<<32)|(uint64_t(message)<<11)|((check^63u)<<5);
        if(corrupt)value^=s.mask;
        s.packet.words={unsigned(value>>32),unsigned(value>>16)&65535u,unsigned(value)&65535u};
        return 0; // Never give the ideal shaft angle to the Arm controller.
    }
    void sample(Circuit& c,unsigned at) override {
        Reversal::sample(c,at);
        auto& in=c.ctrl.in;
        require(!in.angle,"unexpected position shortcut");
        packet.sequence=in.sequence;
        packet.stamp=at;
        packet.good=3;
        packet.reference=ref;
        if(c.broken) {
            if(type=="time")--packet.stamp;
            if(type=="buffer")--packet.sequence;
            if(type=="ready")packet.good=0;
        }
        CurveState copy=state;
        ReadAnswer expected{};
        read_checked(&packet,&copy,&expected);
        profile=check_time.finish(check.simulate(packet,state,answer));
        require(!std::memcmp(&expected,&answer,sizeof(answer)) &&
                !std::memcmp(&state,&copy,sizeof(state)),"receiver mismatch");
        in.angle=answer.data.angle;
        if(answer.monitor.stop)in.enable=0;
    }
    bool report(Circuit& c,int k,double q,double high) override {
        require(calls==unsigned(k)+1 && updates==calls,"sample count");
        auto time=step_time.finish(c.ctrl.instructions);
        auto& a=answer.monitor;
        auto& bits=packet.words;
        std::cout<<c.name<<" "<<k<<" "<<q<<" "<<high<<" "<<c.ctrl.next.stop<<" "
             <<c.ctrl.analog<<" "<<c.active<<" "<<ideal<<" "<<c.ctrl.in.angle<<" "<<packet.reference
             <<" "<<packet.sequence<<" "<<packet.stamp<<" "<<(answer.failure?0u:packet.good)
             <<" "<<a.stop<<" "<<a.movement<<" "<<a.change<<" "<<a.separation
             <<" "<<profile.instructions<<" "<<profile.nominal<<" "<<profile.busy
             <<" "<<time.instructions<<" "<<time.nominal<<" "<<time.busy
             <<" "<<c.ctrl.in.enable<<" "<<c.motor.joint.w<<" "<<c.ctrl.in.request_uA
             <<" "<<latched<<" "<<age<<" "<<reported<<" "<<transmitted<<" "<<status
             <<" "<<bits.first<<" "<<bits.middle<<" "<<bits.last<<" "<<answer.failure
             <<" "<<answer.data.position<<" "<<answer.data.warning<<"\n";
        return true;
    }
};

int main() {
    Cortex cpu("function.text");
    Collector collector("collect.text"),receiver("guard.text");
    TraceCost decode(receiver,"guard.cost"),controller(cpu,"step.cost");
    std::cout<<std::setprecision(14);
    unsigned n,count;
    std::string name,label;
    require(bool(std::cin>>n>>label>>count) && n==1 && label=="warm","warm curve");
    Curves table;
    table.read(count);
    while(std::cin>>name) {
        Circuit rig;
        rig.name=name;
        ReadFixture experiment(collector,receiver,decode,controller);
        rig.coupling=&experiment;
        run_reduced(rig,cpu,table,false,ReadFixture::sensed);
    }
}
