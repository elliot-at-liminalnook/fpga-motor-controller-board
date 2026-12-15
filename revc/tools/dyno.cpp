#include "../plant/witness.hpp"
#include "../plant/dynamometer.hpp"
#include <iostream>
#include <iomanip>
using namespace bench;

struct Couple : Hook {
    dyno::Fixture axis[2];
    Lab& plant;
    explicit Couple(Lab& state):plant(state){}
    void exchange(drive::Motor* m,const double*,double dt) override {
        for(int a=0;a<2;++a)axis[a].advance(m[a],dt,(plant.power_switch>>(6*a))&63);
    }
};

void experiment(const std::string& name) {
    Range p;p.read(std::cin);
    Lab x;p.init(x,drive::Spec::DYNO);
    int duration,coefficient;
    bool silent;
    if(!(std::cin>>duration>>coefficient>>silent) || duration<=100 || duration>20000 ||
       coefficient<=0 || coefficient>=(1<<24))throw std::logic_error("configuration");
    x.m.voltage_ticks=coefficient;x.m.method=19;x.m.max_span=6800;
    Couple y(x);
    for(unsigned i=0;i<2;++i)y.axis[i].read(std::cin,x.motor[i],p.limit,p.span,p.v);
    WitnessSensor second;
    second.prepare(x,p,12,500.,1.,0.,3,true);
    x.preamble(3,0.);
    FixtureTrip trip;
    Input in;
    int first=-1;
    unsigned seen=0,flags[2]={};
    double mean[2]={},largest[2]={};
    for(int t=0;t<(duration+2)*ticks_per_period;++t) {
        if(first<0 && x.m.epoch==ticks_per_period-1) {
            first=t;x.cosim=&y;
        }
        int j=(t-first)%ticks_per_period,k=(t-first)/ticks_per_period;
        in.writes=t==0 ? 3:0;
        if(first>=0 && !j) {
            const unsigned before=in.mask;
            for(unsigned a=0;a<2;++a) {
                auto& d=y.axis[a];
                double output=drive::tau*((x.m.pos>>(16*a))&65535u)/65536.;
                double next=d.begin(k,p.physical(x.sampled_q[a]),output);
                mean[a]=largest[a]=0.;
                int code=d.transmit(k,amp_word(p.word(next)),32768./p.span);
                in.amps[a]=word_amp(int16_t(code));
                if(d.task.trip>=0)in.mask&=~(1u<<a);
            }
            // The FPGA samples selection only on a rising write. Send
            // one final deselected command when the outer task trips.
            in.writes=silent ? in.mask:before;
        }
        x.step(in);
        if(first>=0) {
            for(unsigned a=0;a<2;++a)
                x.pcb.enc[a].joint=angle_word(y.axis[a].stand.body.output.q);
        }
        second.update(x,false,false,false,false,1.);
        trip.update(x,p);
        if(first<0)continue;
        seen|=x.m.live;
        if(j!=x.m.epoch)throw std::logic_error("lost epoch");
        for(unsigned a=0;a<2;++a) {
            flags[a]|=((x.m.disagree>>a)&1u)|(((x.m.frame_error>>a)&1u)<<1)
                |(((x.m.illegal>>a)&1u)<<2)|(((x.m.index_error>>a)&1u)<<3)
                |(((x.m.witness_failure>>(4*a))&15u)<<4)
                |(((x.m.rail>>(3*a))&7u)<<8)|(((x.m.excess>>(3*a))&7u)<<11)
                |(((x.m.pulse_bad>>a)&1u)<<14)|(trip.stop[a] ? (1u<<15):0u);
            mean[a]+=x.mean[a].q/ticks_per_period;
            largest[a]=std::max(largest[a],x.mean[a].phase);
            if(j==ticks_per_period-1) {
                auto& d=y.axis[a];
                d.report(name,a,k,mean[a],p.physical(x.sampled_q[a]),largest[a],
                         (x.m.live>>a)&1u,flags[a],x.motor[a].e.dc);
            }
        }
        if(j==ticks_per_period-1 && k+1==duration) {
            if(seen!=3)throw std::logic_error("axis did not initialize");
            return;
        }
    }
    throw std::logic_error("incomplete dynamometer timing");
}

int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name){experiment(name);std::cout.flush();}
}
