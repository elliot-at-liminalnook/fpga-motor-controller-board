#pragma once
#include "../plant/inline.hpp"

// Apply the control algorithm to the measured current, including output
// hold, transfer inductance and a potential input filter. The shunt and
// the Hall channel have their own noise sources. No actual firmware runs
// outside the inherited comparison of the emulated current function.
struct Front : Coupling {
    inline_shunt::Monitor channel[3],backup[2];
    double secondary=0.,witness_offset=0.,witness_gain=1.;
    int mode=0;
    double sensitivity=0.,group_noise=0.,offset=0.,ratio=1.,scale=1.;
    double analog=0.,hall=0.,quantum=0.,difference=0.;
    double time=0.,limit=0.,other=0.,tracking=0.;
    uint32_t state=0;
    unsigned high=0,extra=0,hall_extra=0;
    double noise() {
        double value=-6.;
        for(int k=0;k<12;++k) {
            state^=state<<13;state^=state>>17;state^=state<<5;
            value+=(state+.5)/4294967296.;
        }
        return value;
    }
    bool imposed() const override {return true;}
    void prepared(Circuit& c) override {
        double hold_ns,reset_ns,nH,compensate_ns,inductance,pole;
        require(bool(std::cin>>mode>>hold_ns>>reset_ns>>nH>>compensate_ns>>sensitivity
              >>analog>>hall>>group_noise>>offset>>ratio>>scale>>limit>>other>>tracking>>state>>secondary>>witness_offset>>witness_gain
              >>inductance>>pole),"front end");
        require(sensitivity>0. && group_noise>=0. && analog>=0. && hall>=0. && ratio>0.
                && secondary>=0. && witness_gain>0. && scale>0. && state!=0 && c.motor.p.pole_C>0.,"scope scale");
        for(auto& ch:channel) {
            ch.model.setup(nH*1.e-9,c.motor.p.shunt_R,compensate_ns*1.e-9,c.ctrl.tau);
            ch.prepare(mode,hold_ns*1.e-9,reset_ns*1.e-9);
        }
        if(secondary>0.)for(auto& ch:backup) {
            ch.model.setup(inductance*1.e-9,c.motor.p.shunt_R,pole*1.e-9,secondary*1.e-9);
            ch.prepare(0,0.,1.e-6);
        }
        quantum=3.3/(4096.*sensitivity);
        c.ctrl.cfg.units=quantum/c.ctrl.cfg.n;
    }
    void begin(Circuit& c,int frame) override {
        time=frame*frame_s;
        high+=unsigned(c.active);
    }
    void motion(Circuit& c,double dt) override {
        for(int j=0;j<3;++j) {
            auto& ch=channel[j];
            ch.advance(time,dt,c.motor.i[j],c.motor.caps.v[j],c.voltage,bool(c.gate&(9u<<j)));
            if(secondary>0. && j<2)backup[j].advance(time,dt,c.motor.i[j],c.motor.caps.v[j],
                                                    c.voltage,bool(c.gate&(9u<<j)));
        }
        time+=dt;
    }
    void convert(Circuit& c,unsigned index) override {
        // All five inputs share the nominal signal scale. Scale is the
        // actual/common ADC reference ratio. Test a gain change separately
        // from the offset of a reference that does not track the ADC.
        for(int j=0;j<5;++j) {
            double x;
            if(j<3) {
                x=channel[j].sample(time);
                difference=std::max(difference,std::abs(channel[j].model.y-c.hold[j]));
                x=x*ratio+analog*noise();
                if(j==0)x+=offset;
                if(std::abs(x)>=limit)++extra;
            } else {
                x=secondary>0. ? backup[j-3].sample(time):c.hold[j];
                x=x*witness_gain+witness_offset+hall*noise();
                if(std::abs(x)>=other)++hall_extra;
            }
            // Tracking uses a ratiometric midpoint on the primary only.
            double mid=j<3 ? 2048.*(1.+tracking*(scale-1.)):2048.;
            if(c.broken && (c.test=="common" || (c.test=="half" && j<3)))x*=.5;
            if(c.broken && c.test=="invert" && j<3)x=-x;
            double reading=(mid+x/quantum)/scale+group_noise*noise();
            c.ctrl.in.raw[index][j]=std::clamp(std::lround(reading),0l,4095l);
        }
    }
    void pulse(unsigned,int) override {}
    void sample(Circuit&,unsigned) override {}
    bool report(Circuit&,int,double,double) override {return false;}
    void audit(const Circuit& c) const {
        int total=0,held=0,skipped=0,shorter=0,inside=0,samples=0;
        double error=0.,peak=0.;
        for(auto& ch:channel) {
            total+=ch.edges;held+=ch.present;skipped+=ch.suppressed;shorter+=ch.close;
            inside+=ch.inside;samples+=ch.captured;
            error=std::max(error,ch.max_step);peak=std::max(peak,ch.peak);
        }
        require(samples==c.frames*int(c.ctrl.cfg.n)*3,"incomplete ADC log");
        double other_peak=std::max(backup[0].peak,backup[1].peak);
        if(secondary>0.)require(backup[0].captured+backup[1].captured==
                    2*c.frames*c.ctrl.cfg.n,"backup accounting");
        std::cout<<c.name<<" "<<total<<" "<<held<<" "<<skipped<<" "<<shorter
                 <<" "<<inside<<" "<<samples<<" "<<error<<" "<<peak
                 <<" "<<extra<<" "<<hall_extra<<" "<<difference<<" "<<high<<" "<<other_peak<<"\n";
    }
};
