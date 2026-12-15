#define SEPARATE_OBSERVER
#include "referee.cpp"
#include "../m0/processor.hpp"

template<class Base>
struct Replay:Supervised<Base> {
    using Parent=Supervised<Base>;
    using Slice=typename Parent::Slice;
    WitnessCPU& checker;
    Parameters constants{};
    MonitorState state{};
    Decision current{};
    Replay(Collector& a,TraceCost& b,TraceCost& c,WitnessCPU& d)
        :Parent(a,b,c),checker(d) {}
    void prepared(Circuit& c) override {
        Parent::prepared(c);
        require(this->pairs==25 && this->midpoint_mode!=0 && this->enabled==7,
                "dedicated configuration");
        checker.initialize(constants,c.span,this->sense.quantum);
    }
    unsigned permit(const Circuit& c,int k,const Referee::Reading& x,
                    const Referee::Check&,const Slice& sample) override {
        const double size=this->sense.quantum;
        Window w{};
        w.seq=unsigned(k)+1;
        w.flags=(c.broken && this->error=="timeout") ? 3u:7u;
        w.count=x.position;
        w.grant=int(std::lround(x.limit*8./size));
        w.report_u=int(std::lround(x.copy[0]/size));
        w.report_v=int(std::lround(x.copy[1]/size));
        std::copy_n(sample.measurements,75,w.adc);
        current=checker.step(constants,w,state);
        // Only the executed decisions change the permit. The double
        // precision observer is available for a separate comparison.
        return current.stop;
    }
    void extra() override {
        auto& z=checker.costs;
        std::cout<<" "<<current.warning<<" "<<current.immediate<<" "<<current.stop
            <<" "<<current.u<<" "<<current.v<<" "<<current.d<<" "<<current.q<<" "<<current.energy
            <<" "<<z.n<<" "<<z.words<<" "<<z.literal<<" "<<z.redirect<<" "<<z.nominal()
            <<" "<<z.busy()<<" "<<z.extra();
    }
};

#ifndef TEST_LINK
static void negatives(WitnessCPU& cpu) {
    Parameters p{};
    cpu.initialize(p,80.,.048828125);
    Window x{};
    x.flags=7;
    std::fill_n(x.adc,75,raw12(2048));
    MonitorState seed{};
    seed.last=~0u;
    // The first valid request has just passed through sequence wrap.
    auto s=seed;
    require(cpu.step(p,x,s).stop==0 && s.last==0,"sequence wrap");
    unsigned tested=0,maxbusy=0;
    auto check=[&](Window damaged,MonitorState start) {
        auto result=cpu.step(p,damaged,start);
        maxbusy=std::max(maxbusy,cpu.costs.busy());
        require(result.stop==8,"bad status or code escaped");
        Window next=x;
        next.seq=start.last+1;
        require(cpu.step(p,next,start).stop==8,"automatic restart");
        ++tested;
    };
    for(unsigned i=0;i<75;++i)for(auto v:{0,4095,4096,65535}) {
        auto bad=x;bad.adc[i]=raw12(v);
        check(bad,seed);
    }
    for(unsigned k=0;k<3;++k) {
        auto bad=x;bad.flags^=1u<<k;check(bad,seed);
    }
    for(int d:{-1,1}) {
        auto bad=x;bad.seq+=unsigned(d);check(bad,seed);
        bad=x;bad.grant=d*(p.span+1);check(bad,seed);
        bad=x;bad.report_v=d*2048;check(bad,seed);
        bad=x;bad.report_u=d*2048;check(bad,seed);
        bad=x;
        std::fill_n(bad.adc+50,25,raw12(2048+d*51));
        auto boundary=seed;
        require(!(cpu.step(p,bad,boundary).stop&8u),"center inclusive boundary");
        bad.adc[61]+=d;
        check(bad,seed);
    }
    for(int k=0;k<5;k++) {
        auto bad=seed;bad.limits[k]=p.span+1;check(x,bad);
    }
    auto bad=x;bad.count=4096;check(bad,seed);
    // A single error of either sign in any slot must be tolerated here.
    unsigned isolated=0;
    for(unsigned i=0;i<75;++i)for(auto v:{-64,64}) {
        auto sample=x;sample.adc[i]=raw12(2048+v);
        auto clean=seed;
        auto r=cpu.step(p,sample,clean);
        require(!r.stop && !r.warning,"single 64-code disturbance");
        ++isolated;
    }
    // Equal-and-opposite substitutions can fake a valid stationary motor.
    // No independent grant or measured activity exists in this case.
    auto stationary=seed;
    for(unsigned i=0;i<12;++i) {
        x.seq=i;
        require(cpu.step(p,x,stationary).stop==0,"resting motor");
    }
    std::cout<<"faults "<<tested<<" "<<isolated<<" "<<maxbusy<<"\n";
}

int main() {
    Cortex cpu("function.text");
    Collector capture("collect.text");
    TraceCost a(capture,"collect.cost"),b(cpu,"step.cost");
    WitnessCPU checker;
    require(bool(std::cin>>checker.exact),"comparison precision");
    negatives(checker);
    std::cout<<std::setprecision(12);
    std::string name;
    int magnetic;
    while(std::cin>>name>>magnetic) {
        Circuit rig;
        rig.name=name;
        if(magnetic) {
            Replay<Magnetic> trial(capture,a,b,checker);
            rig.coupling=&trial;rig.run(cpu);
        } else {
            Replay<Joined> trial(capture,a,b,checker);
            rig.coupling=&trial;rig.run(cpu);
        }
    }
}
#endif
