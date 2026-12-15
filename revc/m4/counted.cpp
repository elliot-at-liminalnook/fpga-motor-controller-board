#define M4_EXTERNAL_LOAD
#include "live.cpp"
#include "trace_cost.hpp"

struct Timing:Coupling {
    TraceCost& meter;
    explicit Timing(TraceCost& m):meter(m) {}
    bool imposed() const override{return true;}
    void prepared(Circuit&) override{}
    void motion(Circuit&,double) override{}
    void pulse(unsigned,int) override{}
    void sample(Circuit&,unsigned) override{}
    void begin(Circuit&,int) override{}
    bool report(Circuit& c,int,double,double) override {
        auto w=meter.finish(c.ctrl.instructions);
        std::cout<<w.nominal<<" "<<w.busy<<" ";
        return false;
    }
};

int main() {
    Cortex cpu("function.text");
    TraceCost meter(cpu,"step.cost");
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {
        Circuit rig;
        Timing measured(meter);
        rig.coupling=&measured;
        rig.name=name;
        rig.run(cpu);
    }
}
