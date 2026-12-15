#pragma once
// Impose a continuous-speed reversal on the voltage-integral plant.
// The controller receives only sampled encoder data. No motion reference
// or future position is available to either executed Arm calculation.
#define AREA_EXTERNAL_LOAD
#include "area.cpp"
#include "collector.hpp"

struct Reversal: Coupling {
    Collector& reader;
    FrameEdges edges{};
    EdgeHistory history{};
    Estimate measured{};
    unsigned calls=0,service=0,state=0,n=0,frame=0,last=0,older=0,updates=0;
    unsigned bits=0,pipeline=0;
    double now=0.,eccentric=0.,ripple=0.,start_angle=0.;
    std::string fault;
    explicit Reversal(Collector& c):reader(c) {}
    bool imposed() const override {return false;}
    void prepared(Circuit& c) override {
        require(bool(std::cin>>bits>>pipeline>>eccentric>>ripple>>fault)
             && bits>=12 && bits<=18 && pipeline<3 && c.motor.p.poles==7
             && (c.ctrl.feed!=2 || (bits==12 && pipeline==0 && eccentric==0 && ripple==0))
             && std::abs(eccentric)<.02 && std::abs(ripple)<.005,"encoder mode");
        require(c.test=="ok" && (c.ctrl.feed>=0 && c.ctrl.feed<=2)
             && c.origin==1200 && c.frames==3200 && std::abs(c.speed)<=24.,
             "incompatible experiment");
        n=c.ctrl.cfg.n;
        const unsigned cut=ticks-4*std::lround(ticks/(8.*n))-c.ctrl.shift;
        edges.confirmed=1;
        edge_start(&history,cut-ticks,unsigned(c.previous)&4095u);
        start_angle=c.motor.joint.q;
    }
    static unsigned capture(const Circuit& c) {
        auto& self=static_cast<Reversal&>(*c.coupling);
        if(c.ctrl.feed==2)return (unsigned(std::lround(c.motor.theta()*4096./tau))*112u)&65535u;
        // Mechanical position is quantized before multiplication by seven.
        double t=c.motor.theta();
        double angle=t+self.eccentric*std::sin(t)+self.ripple*std::sin(16.*t);
        long counts=std::lround(angle*double(1u<<self.bits)/tau);
        unsigned input=unsigned(std::lround(7.*counts*65536./(1u<<self.bits)))&65535u;
        if(self.fault=="direction" && c.broken)input=(0u-input)&65535u;
        if(self.fault=="freeze" && c.broken)input=self.last;
        unsigned returned=input;
        if(self.updates && self.pipeline)returned=self.pipeline==1?self.last:self.older;
        self.older=self.updates?self.last:input;self.last=input;
        ++self.updates;
        return returned;
    }
    void begin(Circuit&,int k) override {
        frame=unsigned(k);now=k*frame_s;
    }
    void motion(Circuit& c,double dt) override {
        now+=dt;
        double ramp=std::clamp((now-.005)/.04,0.,1.);
        double reverse=std::clamp((now-.060)/.08,0.,1.);
        c.motor.joint.w=c.speed*(ramp-2.*reverse);
    }
    void pulse(unsigned at,int count) override {
        require(edges.used<EDGE_CAPACITY,"edge overflow");
        edges.edges[edges.used++]={at,unsigned(count)&4095u};
    }
    void sample(Circuit& c,unsigned timestamp) override {
        if(c.ctrl.feed==2) {
            entries(c,timestamp);
            c.ctrl.in.timed_span=measured.span;
            c.ctrl.in.age=measured.age;
        }
        if(c.broken && fault=="invalid")c.ctrl.in.ready=0;
        ++calls;
    }
    void entries(Circuit& c,unsigned timestamp) {
        edges.now=timestamp;
        edges.position=unsigned(c.previous)&4095u;
        if(c.broken && fault=="direction" && edges.used)
            edges.edges[0].position=(history.last_count+3u)&4095u;
        if(c.broken && fault=="freeze") {
            // Freeze the coherent position latch and timestamp stream.
            edges.position=history.last_count;
            edges.used=0;
            c.ctrl.in.angle=history.last_count*112u&65535u;
        }
        service=reader.read(edges,history,measured);
        state=measured.status;
        edges.used=0;
    }
    bool report(Circuit& c,int k,double q,double high) override {
        require(frame==unsigned(k) && calls==frame+1,"sample missing");
        const auto& in=c.ctrl.in;
        const auto& p=c.motor.joint;
        std::cout<<c.name<<" "<<k<<" "<<p.q-start_angle<<" "<<p.w<<" "<<q<<" "<<high
              <<" "<<in.angle<<" "<<in.timed_span<<" "<<in.age<<" "<<state
              <<" "<<c.ctrl.next.q<<" "<<c.ctrl.next.d<<" "<<in.request_uA
              <<" "<<c.ctrl.next.stop<<" "<<c.ctrl.analog<<" "<<c.active<<" "<<c.ctrl.instructions<<" "<<service<<"\n";
        return true;
    }
};
