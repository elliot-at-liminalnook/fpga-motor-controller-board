#include "accel_fixture.hpp"

int main() {
    Cortex cpu("function.text");
    Collector collector("collect.text");
    std::cout<<std::setprecision(12);
    unsigned n;
    require(bool(std::cin>>n) && n==1,"one thermal state");
    std::string name,label;
    unsigned count=0;
    require(bool(std::cin>>label>>count) && label=="warm","missing hot bridge");
    Curves table;
    table.read(count);
    while(std::cin>>name) {
        Circuit rig;
        rig.name=name;
        Reversal trial(collector);
        rig.coupling=&trial;
        run_reduced(rig,cpu,table,false,Reversal::capture);
    }
}
