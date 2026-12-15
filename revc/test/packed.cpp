#include <iostream>
#include <stdexcept>
#include <cstdint>
#include <algorithm>
#include "../m0/packed.c"

static void check(bool ok) {
    if(!ok)throw std::logic_error("monitor pair invariant");
}

int main() {
    static_assert(sizeof(unsigned)==4 && sizeof(unsigned short)==2);
    uint64_t legal=0,wrong=0,escape=0;
    for(unsigned a=0;a<65536u;++a) {
        unsigned yes=0,miss=0,broken=0;
        for(unsigned b=0;b<65536u;++b) {
            bool allow=(a>0 && a<4095 && b>0 && b<4095);
            unsigned problem=rail_bits((a<<16)|b);
            bool implementation=!(problem&0xf000f000u);
            yes+=implementation;
            miss+=allow!=implementation;
            broken+=allow!=!(problem&0xf000u);
        }
        legal+=yes;wrong+=miss;escape+=broken;
    }
    check(!wrong && legal==4094u*4094u && escape==4094ULL*(65536u-4094u));
    unsigned cases=0,seed=0x776223u,rejected=0;
    Bank in{};
    Reduction out{};
    for(unsigned n=0;n<10000;++n) {
        in.flags=3;in.cycle=n-2u;
        unsigned expected[3]={};
        for(unsigned i=0;i<75;++i) {
            seed=seed*1664525u+1013904223u;
            in.adc[i]=n==0?1:n==1?4094:1+((seed>>8)%4094u);
            expected[i>=50?2:i%2]+=in.adc[i];
        }
        reduce(&in,&out);
        check(!out.bad && out.cycle==in.cycle && out.a==expected[0] &&
              out.b==expected[1] && out.zero==expected[2]);
        ++cases;
        if(n<3)for(auto& sample:in.adc) {
            auto original=sample;
            for(auto fault:{0,4095,4096,8191,65535}) {
                sample=fault;reduce(&in,&out);check(out.bad);++rejected;
            }
            sample=original;
        }
        in.flags^=1u<<(n%32);reduce(&in,&out);check(out.bad);++rejected;
    }
    std::cout<<"{\"checked\":"<<(1ULL<<32)<<",\"valid\":"<<legal<<",\"mismatch\":"
             <<wrong<<",\"upper_lane_escapes\":"<<escape<<",\"windows\":"<<cases
             <<",\"rejected\":"<<rejected<<"}\n";
}
