#define M4_EXTERNAL_LOAD
#include "live.cpp"
#include "stream.hpp"

int main() {
    Cortex cpu("function.text");
    Collector capture("collect.text");
    TraceCost a(capture,"collect.cost"),b(cpu,"step.cost");
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {
        Circuit rig;
        Earlier scenario(capture,a,b);
        rig.name=name;
        rig.coupling=&scenario;
        rig.run(cpu);
    }
}
