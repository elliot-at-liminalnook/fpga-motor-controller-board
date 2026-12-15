#include <algorithm>
#include <iostream>
#include <stdexcept>
static void require(bool ok,const char* message) {if(!ok)throw std::runtime_error(message);}
#include "serial.hpp"

int main() {
    SumsCPU cpu;
    Bank data{};
    unsigned total=0,bad=0,worst=0,words=0,slow=0,seed=77;
    auto check=[&]() {
        // SumsCPU independently recomputes all sums, identities and legality.
        auto result=cpu.measure(data);
        ++total;
        bad+=bool(result.bad);
        worst=std::max(worst,cpu.costs.busy());
        words=std::max(words,cpu.costs.words);
        slow=std::max(slow,cpu.costs.extra());
    };
    for(unsigned i=0;i<512;++i) {
        data.cycle=i-5;data.flags=3;
        for(auto& v:data.adc) {
            seed=seed*1664525u+1013904223u;
            v=i==0 ? 1:i==1 ? 4094:1+(seed>>9)%4094;
        }
        check();
        if(i<3) {
            for(auto& v:data.adc) {
                auto saved=v;
                for(auto x:{0,4095,4096,32768,65534,65535}) {v=x;check();}
                v=saved;
            }
            for(unsigned bit=0;bit<32;++bit) {data.flags=3u^(1u<<bit);check();}
        }
    }
    std::cout<<total<<" "<<bad<<" "<<worst<<" "<<words<<" "<<slow<<"\n";
}
