// Replay time-ordered q commands at the carrier rate on stationary motors.
#include "../plant/lab.hpp"
#include <iostream>
#include <iomanip>
using namespace bench;
struct PeriodMean {
    double q=0,d=0,peak=0,lo=1e10,hi=-1e10,amps=0,word=0,observed_i=0;
    int samples=0;
    void add(const Lab& x, int a) {
        auto& w=x.mean[a];
        q+=w.q;
        d+=w.d;
        lo=std::min(lo,w.lo);
        hi=std::max(hi,w.hi);
        peak=std::max(peak,w.phase);
        if(x.m.sample) {
            amps=x.last_accepted[a];
            word=word_amp(int16_t(observed(x.m,10+a)));
            observed_i=x.sampled_q[a];
            ++samples;
        }
    }
    void output() const {
        if(samples!=1) throw std::logic_error("missing sample");
        std::cout<<" "<<amps<<" "<<word<<" "<<observed_i<<" "<<q/ticks_per_period
            <<" "<<d/ticks_per_period<<" "<<lo<<" "<<hi<<" "<<peak;
    }
};

void run(std::string name) {
    Lab x;
    int cycles,delay,kp,ki;
    double angle,uH,R;
    if(!(std::cin>>cycles>>angle>>x.vbus>>x.substeps>>uH>>R>>delay>>kp>>ki))
        throw std::logic_error("bad scenario");
    if(cycles<10 || delay<0 || delay>1000 || uH<=0. || R<=0.) throw std::logic_error("range");
    if(kp<1 || kp>32767 || ki<1 || ki>32767) throw std::logic_error("gain range");
#ifdef STUDY_GAINS
    x.m.trial_kp=kp;
    x.m.trial_ki=ki;
#else
    if(kp!=1285 || ki!=1333) throw std::logic_error("fixed gain test");
#endif
    x.pcb.shaped=true;
    x.count_delay=delay*18;
    x.fault.delayed=delay!=0;
    for(auto& m:x.motor) {
        m.p.mode=drive::Spec::CLAMP;
        m.p.wire_R=.001;
        m.p.L=uH*1.e-6;
        m.p.R=R;
    }
    x.preamble(3,angle*pi/180.);
    Input in;
    in.writes=3;
    // Start at the next valley. Actuation stays disabled until armed.
    do {x.step(in); in.writes=0;} while(x.m.epoch!=1799);
    for(int j=0;j<cycles;j++) {
        if(!(std::cin>>in.amps[0]>>in.amps[1]))
            throw std::logic_error("missing stimulus");
        PeriodMean measure[2];
        for(int k=0;k<ticks_per_period;k++) {
            in.writes=k==0?3:0;
            x.step(in);
            if(x.m.epoch!=k)throw std::logic_error("epoch");
            for(int a=0;a<2;a++)measure[a].add(x,a);
        }
        std::cout<<name<<" "<<j<<" "<<unsigned(x.m.live)<<" "<<unsigned(x.pcb.GRANTED)
            <<" "<<x.over<<" "<<unsigned(x.m.feedback_ok);
        for(auto& v:measure) v.output();
        std::cout<<"\n";
    }
}
int main(){
    std::cout<<std::setprecision(12);
    std::string key;
    while(std::cin>>key){run(key);std::cout.flush();}
}
