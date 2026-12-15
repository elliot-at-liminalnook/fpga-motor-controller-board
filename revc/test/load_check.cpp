#include "../m4/load_check.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <stdexcept>
static void check(bool value){if(!value)throw std::logic_error("cross check");}
int main() {
    unsigned n=0;
    for(unsigned gear:{8u,12u})for(unsigned load:{0u,4u,780u,49152u,65535u})
        for(unsigned limit:{1u,224u,2548u,4400u})for(unsigned angle=0;angle<65536u;angle++) {
            int ref=int((load*7*gear)%65536u);
            int a=std::abs(ref-int(angle));
            int d=std::min(a,65536-a);
            unsigned fault=cross_check(0,0,81,81,1,angle,load,0xffffffffu,gear,limit);
            check(fault==(unsigned(d)>limit?unsigned(LOAD_DISAGREE):0u));
            ++n;
        }
    check(cross_check(2,2,0,0,1,0,0,0,12,2548)==LOAD_STALE);
    check(cross_check(2,2,0,0,1,0,0,1,11,2548)==LOAD_STALE);
    check(cross_check(2,2,0,0,1,0,65536u,1,12,2548)==LOAD_STALE);
    check(cross_check(2,1,0,0,0,0,0,0,12,2548)==CURRENT_STALE);
    check(cross_check(2,2,-1,1,2,0,0,0,12,2548)==REFERENCE_CHANGED);
    check(cross_check(0,1,-1,1,1,0,0,0,12,2548)==(LOAD_STALE|CURRENT_STALE|REFERENCE_CHANGED));
    check(!cross_check(2,2,0,0,0,0,1024,0,12,2548));
    std::cout<<n<<" circular comparisons, timestamp wrap, range and simultaneous faults\n";
}
