#define TEST_LINK
#include "sentry.cpp"
#include "../m0/intent_cpu.hpp"
#include "../network/permit.hpp"
#include <memory>

// The scheduling harness injects already-buffered arrivals. The host queue
// uses microseconds and the ARM control path executes once per 50 us.
struct PairInput {
    unsigned arrival,checked,status;
    unsigned char command[48],intent[48];
};
struct Source {
    static constexpr transport::u64 start=4294962000ULL;
    static constexpr transport::u64 session=0x1000080000000003ULL;
    std::vector<PairInput> feed;
    Binding binding{};
    std::unique_ptr<transport::Axis> axis;
    std::unique_ptr<transport::Safety> monitor;
    PermitCPU& cpu;
    unsigned code=0,admit=0,refused=0,epoch=0;
    double scale=0.;
    bool stop=false;
    int request=0;
    std::string fault;
    int when=0;
    explicit Source(PermitCPU& exec):cpu(exec) {}
    void boot(Circuit& c,std::istream& trace) {
        static_assert(sizeof(PairInput)==108 && sizeof(unsigned)==4);
        require(bool(trace.read(reinterpret_cast<char*>(&binding),offsetof(Binding,table))),"binding");
        feed.resize(c.frames/20+2);
        require(c.frames%20==0 && bool(trace.read(reinterpret_cast<char*>(feed.data()),
                      sizeof(PairInput)*feed.size())),"traffic");
        require(bool(std::cin>>scale>>fault>>when) && scale>0. && binding.index<4,"motion units");
        unsigned k=binding.key[binding.index];
        transport::Limits l{k&255u,k>>8,1,transport::Loss::release,10.,20.,300.,
                             62.*scale,15000.*scale,1.,1.,.01,0};
        axis=std::make_unique<transport::Axis>(l);
        monitor=std::make_unique<transport::Safety>(binding,start);
        for(int i=-42;i<0;++i)tick(i);
    }
    void tick(int frame) {
        transport::u64 now=start+frame*50;
        bool active=frame>=when;
        bool hard=(active && fault=="stop") || stop;
        bool power=!(active && fault=="supply");
        bool clock=!(active && fault=="clock");
        transport::Health health{session,true,true,true,power,true,clock,hard,frame==-41,0.};
        axis->advance(now,now+5020,health);
        if(frame>=0) {
            // Deadline and stop take precedence over any same-tick arrival.
            monitor->apply(now,clock && power && !hard);
            stop|=monitor->stopped || !axis->output.enabled;
#ifndef OMIT_QUEUE_INHIBIT
            if(stop) {
                monitor->inhibit();
                if(axis->state!=transport::State::blocked)axis->block(transport::Cause::stop);
            }
#endif
        }
        if(frame>=-40) {
            unsigned i=unsigned(frame+40)/20,delta=unsigned(frame+40)%20*50;
            const auto& entry=feed.at(i);
            const auto* motion=delta==entry.arrival?&entry:
                (i && !delta && feed.at(i-1).arrival==1000?&feed.at(i-1):nullptr);
            const auto* safety=delta==entry.checked?&entry:
                (i && !delta && feed.at(i-1).checked==1000?&feed.at(i-1):nullptr);
            if(motion) {
                code=unsigned(axis->accept(motion->command,48,now,now+5020));
                if(code)++refused;
                else ++admit;
            }
            if(safety) {
                monitor->propose(safety->intent,48,safety->status,now,[&](const Delivery& x,const Binding& b){
                    return cpu.invoke(x,b);
                });
            }
        }
        request=stop?0:int(std::lround(1.e6*axis->output.tau/scale));
        epoch=unsigned(axis->output.applied);
    }
};

template<class Base>
struct Directed:Replay<Base> {
    using Parent=Replay<Base>;
    Source source;
    std::istream& records;
    int sent=0;
    double velocity=0.,angle=0.,effort=0.;
    unsigned pulse[3]{};
    Directed(Collector& a,TraceCost& b,TraceCost& c,WitnessCPU& d,PermitCPU& e,std::istream& f)
      :Parent(a,b,c,d),source(e),records(f) {}
    void prepared(Circuit& c) override {
        Parent::prepared(c);
        source.boot(c,records);
    }
    void begin(Circuit& c,int k) override {
        Parent::begin(c,k);
#ifndef OMIT_QUEUE_INHIBIT
        source.stop|=c.ctrl.analog || c.ctrl.bad>=0;
#endif
        source.tick(k);
        if(source.stop) {c.ctrl.analog=true;c.active=false;}
    }
    void sample(Circuit& c,unsigned at) override {
        c.ctrl.in.request_uA=source.request;
        Parent::sample(c,at);
        // Override the old fixture's copy of the main request. The
        // actual external trajectory now comes from the second decoder.
        this->grant=source.monitor->allowed*this->sense.quantum/8.;
        sent=c.ctrl.in.request_uA;
    }
    bool report(Circuit& c,int k,double current,double peak) override {
        velocity=c.motor.joint.w;angle=c.motor.joint.q;effort=c.motor.dc_A;
        for(unsigned i=0;i<3;++i)pulse[i]=c.ctrl.pending[i];
        return Parent::report(c,k,current,peak);
    }
    void extra() override {
        Parent::extra();
        auto& x=source;
        std::cout<<" "<<x.epoch<<" "<<x.admit<<" "<<x.refused<<" "<<x.code
            <<" "<<unsigned(x.axis->state)<<" "<<unsigned(x.axis->cause)
            <<" "<<x.monitor->published<<" "<<x.monitor->declined<<" "<<x.monitor->missed
            <<" "<<x.monitor->stopped<<" "<<x.stop<<" "<<x.monitor->allowed
            <<" "<<x.request<<" "<<sent<<" "<<angle<<" "<<velocity<<" "<<effort
            <<" "<<pulse[0]<<" "<<pulse[1]<<" "<<pulse[2];
    }
};

int main() {
    Cortex cpu("function.text");
    Collector capture("collect.text");
    TraceCost a(capture,"collect.cost"),b(cpu,"step.cost");
    WitnessCPU checker;
    PermitCPU second;
    std::ifstream data("traffic",std::ios::binary);
    std::cout<<std::setprecision(12);
    std::string name;
    int magnetic;
    while(std::cin>>name>>magnetic) {
        Circuit rig;
        rig.name=name;
        if(magnetic) {
            Directed<Magnetic> trial(capture,a,b,checker,second,data);
            rig.coupling=&trial;rig.run(cpu);
        } else {
            Directed<Joined> trial(capture,a,b,checker,second,data);
            rig.coupling=&trial;rig.run(cpu);
        }
    }
    require(data.peek()==EOF,"unused traffic");
}
