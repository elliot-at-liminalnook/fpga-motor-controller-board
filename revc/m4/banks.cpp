#include "magnetic.hpp"
#include "bank_test.hpp"

struct Faults {
    unsigned events=0,readings=0,stale=0,accepted=0;
    double hidden=0.;
    void check(Candidate& alt,const Ring& ring) {
        const auto& packet=ring.bank;
        unsigned n=ring.groups;
        unsigned side=(packet.sequence-1u)&1u;
        // Exercise both halves and every lane with a missing/extra flag,
        // error status or wrong transfer count.
        for(unsigned j=0;j<5;++j) {
            for(unsigned k=0;k<6;++k) {
                auto p=packet;
                if(k<3)p.dma^=2u<<(4*j+k);
                if(k==3)p.adc_bad=1u<<j;
                if(k==4)--p.left[j];
                if(k==5)++p.left[j];
                injected(alt,p,1u,n);++events;
            }
            for(unsigned k=0;k<n;++k) {
                auto p=packet;
                for(unsigned value:{0u,4095u,4096u,65535u}) {
                    p.ring[(2*j+side)*n+k]=sample(value);
                    compare_host(p,n);
                    injected(alt,p,2u,n);++readings;
                }
            }
        }
        auto p=packet;
        --p.sequence;
        injected(alt,p,1u,n);
        ++events;
        // Hypothetical source returns plausible zero codes with correct
        // metadata. A buffer check alone should not establish freshness.
        p=packet;
        for(auto& v:p.ring)v=2048;
        Result actual{},bad{};
        auto state=alt.state;
        alt.core.evaluate(packet,state,actual);
        state=alt.state;
        alt.core.evaluate(p,state,bad);
        ++stale;
        if(!bad.stop) {
            ++accepted;
            hidden=std::max(hidden,std::abs(double(actual.q-bad.q)));
        }
    }
};

template<class Base>
struct BankTrial: Base {
    Candidate& scalar;
    Candidate& packed;
    Ring ring;
    Faults faults;
    unsigned n;
    BankTrial(Collector& a,TraceCost& r,TraceCost& c,Candidate& s,Candidate& p,unsigned count):
              Base(a,r,c),scalar(s),packed(p),n(count) {}
    void prepared(Circuit& c) override {
        Base::prepared(c);
        require(c.ctrl.cfg.n==n,"wrong specialized kernel");
        unsigned before=0;
        // Independent historical sample count, on the time axis.
        while(before<n && (before+.5)*ticks/n<c.ctrl.shift)++before;
        ring.start(n,before);
        for(Candidate* variant:{&scalar,&packed}) {
            variant->state={};
            variant->core.setup(c.ctrl.cfg);
        }
    }
    void convert(Circuit& c,unsigned k) override {
        Base::convert(c,k);
        ring.write(k,c.ctrl.in.raw[k]);
    }
    void sample(Circuit& c,unsigned when) override {
        Base::sample(c,when);
        ring.snapshot(c.ctrl.in);
        compare_host(ring.bank,n);
        if((this->frame==100 || this->frame==101) && c.name.find("nominal")!=std::string::npos)
            faults.check(packed,ring);
        for(Candidate* variant:{&scalar,&packed}) {
            variant->stats=variant->core.evaluate(ring.bank,variant->state,variant->result);
        }
    }
    bool report(Circuit& c,int k,double current,double peak) override {
        auto original=this->controller.finish(c.ctrl.instructions);
        auto emit=[](TraceCost::Window x){
            std::cout<<" "<<x.instructions<<" "<<x.nominal<<" "<<x.busy;
        };
        std::cout<<k<<" "<<this->midpoint<<" "<<this->last_conversion<<" "<<c.ctrl.next.stop
                 <<" "<<current<<" "<<peak;
        emit(this->acquisition);
        emit(original);
        for(Candidate* variant:{&scalar,&packed}) {
            require(!std::memcmp(&variant->result,&c.ctrl.next,sizeof(Result)) &&
                    !std::memcmp(&variant->state,&c.ctrl.hist,sizeof(History)),
                    "bank changed current result or state");
            emit(variant->stats);
        }
        std::cout<<"\n";
        return true;
    }
    void run(Cortex& cpu,const std::string& name) {
        Circuit rig;
        rig.name=name;rig.coupling=this;
        rig.run(cpu);
        std::cout<<name<<" "<<faults.events<<" "<<faults.readings<<" "
                 <<faults.stale<<" "<<faults.accepted<<" "<<faults.hidden<<"\n";
    }
};

int main(int argc,char** argv) {
    static_assert(sizeof(unsigned)==4 && sizeof(sample)==2);
    require(argc==2,"bank group argument");
    unsigned count=unsigned(std::stoul(argv[1]));
    Cortex cpu("function.text");
    Collector capture("collect.text");
    TraceCost a(capture,"collect.cost"),b(cpu,"step.cost");
    Candidate scalar("scalar.text","scalar.cost"),packed("packed.text","packed.cost");
    std::cout<<std::setprecision(12);
    std::string name;
    bool magnetic;
    while(std::cin>>magnetic>>name) {
        if(magnetic) {
            BankTrial<Magnetic> drive(capture,a,b,scalar,packed,count);
            drive.run(cpu,name);
        } else {
            BankTrial<Joined> drive(capture,a,b,scalar,packed,count);
            drive.run(cpu,name);
        }
    }
}
