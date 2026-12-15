#define TEST_LINK
#include "sentry.cpp"
#include "bank_test.hpp"
#include "../m0/serial.hpp"

struct Wire {unsigned low, high, top;};

// Repack at the simulated serial boundary. This independent bit walk
// checks the 12-bit controller writes against the byte representation.
static Wire bridge(Wire x,bool compact) {
    Wire out{};
    auto* from=reinterpret_cast<const unsigned char*>(&x);
    auto* to=reinterpret_cast<unsigned char*>(&out);
    unsigned used=0;
    for(unsigned i=0;i<96;++i) {
        if(i%16>=12) {
            if(compact)require(!(from[i/8]&(1u<<(i%8))),"invalid high padding");
            continue;
        }
        unsigned a=compact?i:used,b=compact?used:i;
        if(from[a/8]&(1u<<(a%8)))to[b/8]|=1u<<(b%8);
        ++used;
    }
    require(used==72,"serial length");
    return out;
}

struct Signal {
    Candidate output;
    std::array<uint16_t,256> table{};
    Signal():output("emit.text","emit.cost") {
        std::ifstream f("table",std::ios::binary);
        require(bool(f.read(reinterpret_cast<char*>(table.data()),512)),"table format");
    }
    void begin(Circuit& c,unsigned session) {
        output.state={};
        output.core.setup(c.ctrl.cfg);
        auto& reader=output.core;
        auto start=reader.cfg+sizeof(Settings);
        reader.test(uc_mem_write(reader.u,start,table.data(),512));
        reader.test(uc_mem_write(reader.u,start+512,&session,4));
    }
    Wire evaluate(const Ring& ring) {
        Wire out{};
        auto& reader=output.core;
        reader.test(uc_mem_write(reader.u,reader.answer+sizeof(Result),&out,sizeof(out)));
        output.stats=reader.evaluate(ring.bank,output.state,output.result);
        reader.test(uc_mem_read(reader.u,reader.answer+sizeof(Result),&out,sizeof(out)));
        return out;
    }
};

template<class Base>
struct Combined:Replay<Base> {
    using Parent=Replay<Base>;
    using Slice=typename Parent::Slice;
    Signal& signal;
    Decoder& receiver;
    TimedCPU& observed;
    SumsCPU& earlier;
    bool staged;
    Ring ring;
    unsigned key=0,mask=0,problem=0,base=0;
    std::string action;
    Wire previous{},message{},source{};
    unsigned runtime=0;
    Combined(Collector& a,TraceCost& b,TraceCost& c,TimedCPU& d,Signal& e,Decoder& g,SumsCPU& h,bool early)
        :Parent(a,b,c,d),signal(e),receiver(g),observed(d),earlier(h),staged(early) {}
    void prepared(Circuit& c) override {
        Parent::prepared(c);
        require(bool(std::cin>>key>>action>>mask>>base) && !(base&1) && key>0 && key<=65535,"wire input");
        signal.begin(c,key);
        signal.output.state.previous=base;
        receiver.begin(key);
        for(auto z:c.ctrl.cfg.zero)require(z==0.f,"feedback offset");
        unsigned groups=c.ctrl.cfg.n;
        unsigned before=0;
        while(before<groups && (before+.5)*ticks/groups<c.ctrl.shift)++before;
        ring.start(groups,before);
    }
    void convert(Circuit& c,unsigned index) override {
        Parent::convert(c,index);
        ring.write(index,c.ctrl.in.raw[index]);
    }
    void sample(Circuit& c,unsigned at) override {
        Parent::sample(c,at);
        // Repeat the plausible substitution in both simulated memory
        // representations. The converter status stays valid.
        if(c.broken && (this->error=="zero" ||
            (this->error=="once" && int(this->frame)==c.origin))) {
            for(unsigned j=0;j<5;++j)
                for(unsigned k=0;k<ring.groups;++k)
                    ring.bank.ring[(2*j+(this->frame&1u))*ring.groups+k]=2048u;
        }
        ring.snapshot(c.ctrl.in);
        ring.bank.sequence+=base;
        previous=source;
        source=signal.evaluate(ring);
        if(receiver.cfg.unit==12)source=bridge(source,true);
    }
    unsigned permit(const Circuit& c,int k,const Referee::Reading& x,
                    const Referee::Check&,const Slice& sample) override {
        auto& alt=signal.output;
        auto actual=alt.state;
        actual.previous-=base;
        require(!std::memcmp(&c.ctrl.hist,&actual,sizeof(History)) &&
                !std::memcmp(&c.ctrl.next,&alt.result,sizeof(Result)),"pulse path mismatch");
        message=source;
        unsigned bits=receiver.cfg.bits,expected=base+unsigned(k+1);
        unsigned elapsed=bits==72 ? 565:504,flags=7;
        if(k==c.origin) {
            if(action=="late")elapsed=641;
            if(action=="endpoint")elapsed=640;
            if(action=="replay")message=previous;
            if(action=="short")--bits;
            if(action=="empty")bits=0;
            if(action=="status")flags=5;
            if(action=="low")message.low^=mask;
            if(action=="high")message.high^=mask;
            if(action=="top")message.top^=1u;
            if(action=="context" || action=="alias")receiver.begin(key^1u);
            if(action=="alias")expected^=0x1000000u;
            if(bits==72) {
                if(action=="sparse"){message.low^=0x4005u;message.high^=0x08000000u;message.top^=0x90u;}
                if(action=="large"){message.low^=0x100u;message.high^=0x88000000u;message.top^=0xc1u;}
            } else {
                if(action=="sparse"){message.low^=1u;message.high^=0xc1880000u;}
                if(action=="large"){message.low^=0x80403u;message.high^=0x21000000u;}
            }
        }
        Reduction sums{};
        earlier.costs={};
        if(staged) {
            Bank data{};
            data.flags=3;
            data.cycle=unsigned(k+1);
            std::copy_n(sample.measurements,75,data.adc);
            if(k==c.origin) {
                if(action=="local")data.flags=2;
                if(action=="stale")--data.cycle;
                if(action=="invalid")data.adc[37]=4095;
            }
            sums=earlier.measure(data);
            if(action=="overflow" && k==c.origin)sums.b=0xffffffffu;
        }
        auto data=receiver.cfg.unit==12?bridge(message,false):message;
        if(action=="padding" && k==c.origin)data.high^=0x80000000u;
        Transfer packet{data.low,data.high,data.top,expected,bits,flags,elapsed};
        auto decoded=receiver.check(packet);
        problem=decoded.bad;
        runtime=elapsed;
        if(!c.ctrl.next.stop && (k!=c.origin || action=="ok" || action=="endpoint")) {
            require(!problem && decoded.u==std::lround(x.copy[0]/this->sense.quantum)
                    && decoded.v==std::lround(x.copy[1]/this->sense.quantum),"wrong report");
        }
        if(k==c.origin && (action=="context" || action=="alias"))receiver.begin(key);
        Window w{};
        w.seq=unsigned(k)+1;
        w.flags=problem?3u:7u;
        w.count=x.position;
        w.grant=int(std::lround(x.limit*8./this->sense.quantum));
        w.report_u=decoded.u;
        w.report_v=decoded.v;
        std::copy_n(sample.measurements,75,w.adc);
        observed.latest={};
        this->current=staged?consume(observed,this->constants,w,sums,this->state):
                              observed.step(this->constants,w,this->state);
        return this->current.stop;
    }
    void extra() override {
        Parent::extra();
        auto& emit=signal.output.stats;
        auto& rx=receiver.costs;
        auto& samples=observed.latest;
        std::cout<<" "<<source.low<<" "<<source.high<<" "<<source.top<<" "<<message.low<<" "<<message.high<<" "<<message.top
            <<" "<<runtime<<" "<<problem<<" "<<this->midpoint<<" "<<this->last_conversion
            <<" "<<this->acquisition.busy<<" "<<emit.instructions<<" "<<emit.nominal
            <<" "<<emit.busy<<" "<<rx.nominal()<<" "<<rx.busy()<<" "<<rx.extra()
            <<" "<<samples.busy()<<" "<<samples.extra()
            <<" "<<earlier.costs.busy()<<" "<<earlier.costs.extra();
    }
};

int main() {
    Cortex drive("function.text");
    Collector capture("collect.text");
    TraceCost a(capture,"collect.cost"),b(drive,"step.cost");
    TimedCPU monitor;
    Decoder receive;
    Signal transmitter;
    SumsCPU first;
    bool early=false;
    require(bool(std::cin>>early>>receive.poly>>receive.cfg.bits>>receive.cfg.unit)
            && (receive.cfg.unit==8 || receive.cfg.unit==12) && (receive.poly==0x1021 || receive.poly==0x3d65)
            && (receive.cfg.bits==64 || receive.cfg.bits==72),
            "wire settings");
    std::cout<<std::setprecision(12);
    std::string name;
    int magnetic;
    while(std::cin>>name>>magnetic) {
        Circuit rig;
        rig.name=name;
        if(magnetic) {
            Combined<Magnetic> trial(capture,a,b,monitor,transmitter,receive,first,early);
            rig.coupling=&trial;
            rig.run(drive);
        } else {
            Combined<Joined> trial(capture,a,b,monitor,transmitter,receive,first,early);
            rig.coupling=&trial;
            rig.run(drive);
        }
    }
}
