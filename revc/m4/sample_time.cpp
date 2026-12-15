// Sweep acquisition timing with the same arithmetic and acquisition code
// used on the coupled arm. The shaft trajectory is imposed in this test.
#include "limb_capture.hpp"

struct Readout: Coupling {
    Cortex& core;
    TraceCost& step;
    LimbCapture stream;
    Readout(Cortex& c,TraceCost& s):core(c),step(s),stream(s) {}
    bool imposed() const override{return true;}
    void prepared(Circuit& c) override{stream.setup(c,core);}
    void pulse(unsigned at,int count) override{stream.input.pulse(at,count);}
    void motion(Circuit& c,double dt) override{stream.motion(c,dt);}
    void convert(Circuit& c,unsigned j) override{stream.convert(c,j);}
    void sample(Circuit& c,unsigned when) override{stream.sample(c,when);}
    void begin(Circuit& c,int j) override{stream.begin(c,j);}
    bool report(Circuit& c,int,double,double) override {
        auto w=step.finish(c.ctrl.instructions);
        stream.finish(c,w);
        std::cout<<w.nominal<<" "<<w.busy<<" ";
        return false;
    }
};

int main() {
    Cortex core("function.text");
    TraceCost meter(core,"step.cost");
    std::ofstream file("readout.log");
    file<<std::setprecision(17);
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {
        Circuit rig;
        Readout link(core,meter);
        rig.name=name;
        rig.coupling=&link;
        rig.run(core);
        file<<name;
        link.stream.record(file);
        file<<"\n";
    }
}
