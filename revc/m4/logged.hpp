// The writer consumes a copy of the preceding period. Only the test
// fixture can see both memory spaces. No release input is connected here.
#pragma once
#include "observed.hpp"
#include "tap.hpp"

struct Incident {
    PulsePacket prior;
    EdgeBank edges;
    unsigned verdict,tag;
};
static_assert(sizeof(Incident)==76 && sizeof(TagSetup)==1028);
static std::ofstream retained("retained",std::ios::binary);

template<class T>
static void put(const T& x) {
    retained.write(reinterpret_cast<const char*>(&x),sizeof(x));
}

template<class Base>
struct Logged:Observed<Base> {
    using Parent=Observed<Base>;
    using Parent::Parent;
    std::unique_ptr<RecordCPU> writer;
    Recorder r{};
    Observe shadow{};
    Incident incident{};
    unsigned mode=0,sent_count=0,waiting=0;

    void prepared(Circuit& c) override {
        Parent::prepared(c);
        require(bool(std::cin>>mode) && mode<=4,"recording mode");
        if(mode)writer=std::make_unique<RecordCPU>();
        r.step=10;
        r.pre=150;
        r.post=50;
        r.session=4170055;
    }

    void begin(Circuit& c,int k) override {
        if(mode && k>=2) {
            if(mode==1 && k%20<2)shadow.flags|=LOG_POP;
            if(mode==3)shadow.flags|=LOG_FAILED;
            Readout reply{};
            writer->observe(r,shadow,reply);
            sent_count+=reply.valid;
            waiting=std::max(waiting,r.level);
            require(!(reply.reason&1u),"invalid recorder state");
        }
        // Deliberate fault in the disposable fixture. Leak queue pressure
        // into one motor timer count. The comparison must catch this.
        if(mode==4 && r.level==FIFO && k==360)++c.ctrl.pending[0];
        Parent::begin(c,k);
        if(!mode || !k)return;
        // Observed has sampled the edges for k using the report from k-1.
        // Consume these values only at k+1, after both have arrived.
        shadow={};
        shadow.tick=unsigned(k);
        shadow.tag=8400u*unsigned(k)+unsigned(c.pace.total);
        shadow.flags=LOG_STREAM;
        shadow.code=this->bad;
        if(this->packet.received) {
            require(this->packet.sequence==unsigned(k),"misaligned report");
            std::memcpy(shadow.payload.word,this->packet.word,16);
        } else shadow.payload.word[0]=shadow.tick; // invalid type nibble denotes no report
        if(k==1840 && !this->bad)shadow.flags|=LOG_TRIGGER;
        if(this->bad && !incident.verdict)
            incident={this->packet,this->bank,this->bad,shadow.tag};
    }

    void finish() {
        put(unsigned(gate_path.size()));
        retained.write(gate_path.data(),gate_path.size());
        gate_path.clear();
        for(unsigned x:{mode,sent_count,r.lost,r.level,r.io_error,waiting,r.trigger,r.when,r.tag,
                        r.first_code,r.first_tick,r.first_tag,r.taken,r.incomplete,r.mode,
                        writer?writer->maximum:0,writer?writer->steps:0})put(x);
        put(r.first);
        put(incident);
        for(unsigned i=0;i<r.taken;++i)put(r.ram[1u-r.bank][(r.begin+i)&255u]);
        require(retained.good(),"missing log export");
    }
};

// A separate invocation receives only recovered records and the versioned
// decoder configuration. The comparison omits the saved answer as input.
static int replay_incidents() {
    TagSetup config{};
    if(!std::cin.read(reinterpret_cast<char*>(&config),sizeof(config)))return 2;
    while(std::cin.peek()!=EOF) {
        PulsePacket p{};
        EdgeBank b{};
        if(!std::cin.read(reinterpret_cast<char*>(&p),sizeof(p)))return 3;
        if(!std::cin.read(reinterpret_cast<char*>(&b),sizeof(b)))return 4;
        StageCPU first("request.text"),second("quick.text");
        auto a=first.run<PulsePacket,Anticipated>(p,config,request_stage);
        auto y=second.run<EdgeBank,CaptureDecision>(b,a,edge_stage);
        std::cout<<a.bad<<" "<<y.bad<<" "<<a.sequence<<" "<<a.epoch<<" "<<a.report_u<<" "<<a.report_v<<"\n";
    }
    return 0;
}
