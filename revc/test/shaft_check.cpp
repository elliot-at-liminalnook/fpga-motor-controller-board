#include "../m4/shaft_check.h"
#include <cmath>
#include <iostream>
#include <stdexcept>
static void check(bool v){if(!v)throw std::logic_error("mechanical check");}

int main() {
    unsigned sampled=0;
    for(unsigned gear:{8u,12u})for(unsigned rotor:{0u,1u,256u,2047u,4095u})
        for(unsigned load=0;load<65536;load++) {
            ShaftHistory history{rotor,0u,0u};
            int a=int(rotor)*16;
            int b=int(gear*load%65536u);
            int e=std::min(std::abs(a-b),65536-std::abs(a-b));
            unsigned verdict=shaft_check(&history,1u,1u,0u,0u,load,gear,2548u);
            check(verdict==(e>364?unsigned(SHAFT_DIFFER):0u));
            ++sampled;
        }
    for(unsigned k=0;k<4096;k++) {
        ShaftHistory h{};
        unsigned phase=(k*112u)%65536u;
        check(!shaft_check(&h,1,0,k,phase,0,12,2548));
        check(shaft_check(&h,1,0,k,phase^16,0,12,2548)==ROTOR_WORD);
        check(h.last_rotor==k);
    }
    for(int d:{-263,-262,262,263}) {
        ShaftHistory h{0u,unsigned(-d)&65535u,1u};
        check(bool(shaft_check(&h,2,1,0,0,0,8,2548)&OUTPUT_JUMP)==(std::abs(d)>262));
    }
    std::cout<<sampled<<" shaft pairs, 4096 mappings and four jump boundaries\n";
}
