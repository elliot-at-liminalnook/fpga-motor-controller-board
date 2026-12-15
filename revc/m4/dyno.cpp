#define M4_EXTERNAL_LOAD
#include "live.cpp"
#include "collector.hpp"
#include "../plant/dynamometer.hpp"

// Apply the same winding model with the existing emulated current
// controller. Encoder delivery and the outer task execute on the host.
// Modes 0 and 1 retain imposed speed. Mode 2 reacts to load torque.
struct Machine : Coupling {
    Collector& receiver;
    unsigned service=0;
    explicit Machine(Collector& core):receiver(core) {}
    dyno::Fixture d;
    EdgeHistory data{};
    FrameEdges entries{};
    Estimate velocity{};
    unsigned mode=1,axis=0,transitions=0,at=0,tag=0;
    unsigned offset=0;
    std::string damage;
    double demand=0.;
    bool imposed() const override {return mode<2;}
    void prepared(Circuit& c) override {
        require(c.ctrl.feed==2 && c.ctrl.cfg.n==7 && c.ctrl.shift==1680,"capture clock");
        require(mode<=2 && axis<2,"mode");
        if(mode==2)d.read(std::cin,c.motor,c.limit,c.span,c.voltage);
        if(damage=="wrap")offset=0xfff50000;
        entries.confirmed=1;
        edge_start(&data,offset-2280u,unsigned(c.previous)&4095u);
    }
    void begin(Circuit& c,int frame) override {
        at=frame;
        if(mode==2) {
            // Model a fresh 16-bit external encoder. The intended serial
            // interface, latency and independent plausibility are open.
            double angle=d.stand.body.output.q;
            double value=std::round(angle*65536./drive::tau)*drive::tau/65536.;
            demand=d.begin(frame,c.ctrl.next.q,value);
        }
    }
    void motion(Circuit& c,double dt) override {if(mode==2)d.advance(c.motor,dt,c.gate);}
    void pulse(unsigned when,int count) override {
        if(entries.used>=EDGE_CAPACITY) {
            entries.confirmed=0;return;
        }
        entries.edges[entries.used++]={when+offset,unsigned(count)&4095u};
    }
    void sample(Circuit& c,unsigned now) override {
        auto& x=c.ctrl.in;
        entries.now=now+offset;
        entries.position=unsigned(c.previous)&4095u;
        if(c.broken) {
            if(damage=="missing")entries.confirmed=0;
            if(damage=="omitted" && entries.used)--entries.used;
            if(damage=="time" && entries.used)entries.edges[0].stamp=entries.now+1u;
            if(damage=="direction" && entries.used)
                entries.edges[0].position=(data.last_count+2u)&4095u;
            if(damage=="fifo")entries.used=EDGE_CAPACITY+1u;
        }
        transitions=entries.used;
        service=receiver.read(entries,data,velocity);
        entries.used=0;
        entries.confirmed=1;
        if(mode) {
            x.timed_span=velocity.span;x.age=velocity.age;
        }
        if(mode==2) {
            x.request_uA=d.transmit(at,int(std::nearbyint(demand*1.e6)),1.e6);
            if(d.task.trip>=0)x.enable=0;
        }
        tag=velocity.status;
    }
    bool report(Circuit& c,int k,double current,double high) override {
        auto& next=c.ctrl.next;
        if(mode==2)
            d.report(c.name,axis,k,current,next.q,high,c.active,next.stop,c.motor.e.dc,tag,service,c.ctrl.instructions,transitions);
        else
            std::cout<<c.name<<" "<<k<<" "<<current<<" "<<high<<" "<<next.stop<<" "
                <<c.active<<" "<<c.ctrl.in.timed_span<<" "<<c.ctrl.in.age<<" "
                <<transitions<<" "<<tag<<" "<<c.ctrl.instructions<<" "<<service<<"\n";
        return true;
    }
};

int main() {
    Cortex cpu("function.text");
    Collector parser("collect.text");
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {
        Circuit rig;
        Machine fixture(parser);
        rig.name=name;
        rig.coupling=&fixture;
        if(!(std::cin>>fixture.mode>>fixture.axis>>fixture.damage))
            throw std::logic_error("invalid test mode");
        rig.run(cpu);
    }
}
