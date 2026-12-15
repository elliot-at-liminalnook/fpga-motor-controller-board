#include "../m0/check_timing.hpp"
#include "../m0/aligned.c"
#include <iostream>

int main() {
    StageCPU cpu("orient.text");
    Calibration cfg{};
    PositionFrame input{};
    unsigned count=0,maximum=0;
    while(std::cin>>cfg.pairs>>cfg.offset>>cfg.reverse>>cfg.session
        >>input.sample.first>>input.sample.middle>>input.sample.last>>input.session>>input.fresh) {
        auto result=cpu.run<PositionFrame,Resolved>(input,cfg,resolve);
        ++count;
        maximum=std::max(maximum,cpu.costs.busy()+cpu.costs.words);
        std::cout<<result.reason<<" "<<result.oriented<<" "<<result.old<<"\n";
    }
    if(!std::cin.eof())return 2;
    std::cout<<count<<" "<<maximum<<"\n";
}
