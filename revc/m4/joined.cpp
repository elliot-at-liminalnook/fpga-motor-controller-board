// One fixture executes the capture and current arithmetic on the same
// samples while continuing to use the three-phase switched plant.
#define M4_EXTERNAL_LOAD
#include "live.cpp"
#include "stream.hpp"
#include "front.hpp"

struct Joined : Earlier {
    using Earlier::Earlier;
    Front sense;
    std::array<unsigned,20> stamp{};
    unsigned groups=0,arrivals=0;
    void prepared(Circuit& c) override {
        sense.prepared(c);
        Earlier::prepared(c);
        groups=c.ctrl.cfg.n;
        require(early && groups<=stamp.size(),"late or missing conversion setup");
    }
    void begin(Circuit& c,int n) override {
        sense.begin(c,n);
        Earlier::begin(c,n);
        arrivals=0;
    }
    void motion(Circuit& c,double dt) override {
        Earlier::motion(c,dt);
        sense.motion(c,dt);
    }
    void convert(Circuit& c,unsigned index) override {
        require(index<groups,"ADC index");
        unsigned now=std::lround(sense.time/tick);
        if(frame>0)require(now==stamp[index]+ticks,"conversion period");
        stamp[index]=now;
        ++arrivals;
        sense.convert(c,index);
    }
    void sample(Circuit& c,unsigned when) override {
        // Verify actual times, including groups from the prior frame.
        for(unsigned j=0;j<groups;++j) {
            if(!frame && !stamp[j])continue;
            require(stamp[j]+(groups-j-1u)*(ticks/groups)==when,
                    "wrong sample window or aliased conversion");
        }
        Earlier::sample(c,when);
    }
    bool report(Circuit& c,int k,double current,double peak) override {
        require(arrivals==groups,"conversion count");
        return Earlier::report(c,k,current,peak);
    }
};

int main() {
    Cortex cpu("function.text");
    Collector capture("collect.text");
    TraceCost a(capture,"collect.cost"),b(cpu,"step.cost");
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {
        Circuit rig;
        Joined scenario(capture,a,b);
        rig.name=name;
        rig.coupling=&scenario;
        rig.run(cpu);
        scenario.sense.audit(rig);
    }
}
