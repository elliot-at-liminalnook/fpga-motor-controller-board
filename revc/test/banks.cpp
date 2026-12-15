#include <cstdint>
#include <cstddef>
#include <iostream>
#include <stdexcept>
#include <cstring>
typedef unsigned short sample;
#include "../m4/bank.h"

static void check(bool ok) {
    if(!ok)throw std::logic_error("bank invariant");
}

int main() {
    static_assert(sizeof(unsigned)==4 && sizeof(sample)==2);
    static_assert(offsetof(SampleBank,ring)==56);
    // Every value of both ADC half words including arbitrary corruptions.
    // The reference classifies the halves separately as unsigned values.
    uint64_t matches=0,legal=0,leaked=0;
    for(unsigned top=0;top<65536u;++top) {
        unsigned ok=0,accepted=0,mutation=0;
        for(unsigned low=0;low<65536u;++low) {
            unsigned pair=low+(top<<16);
            bool reference=low>0 && low<4095 && top>0 && top<4095;
            bool test=rail_pair(pair)==0;
            ok+=test==reference;
            accepted+=test;
            // Broken fixture ignores corruption of the upper lane.
            bool damaged=rail_pair((pair&65535u)|0x08000000u)==0;
            mutation+=damaged!=reference;
        }
        matches+=ok;legal+=accepted;leaked+=mutation;
    }
    check(matches==(1ULL<<32) && legal==4094u*4094u && leaked==4094ULL*(65536u-4094u));
    SampleBank input{};
    unsigned windows=0,events=0,changes=0;
    uint32_t seed=1492165;
    for(unsigned n=3;n<=20;++n) {
        for(unsigned seq:{1u,2u,0xffffffffu,0u}) {
            input.sequence=seq;
            unsigned b=(seq-1u)&1u;
            input.dma=b?0x33333u:0x55555u;
            for(auto& c:input.left)c=(b+1u)*n;
            check(window_ready(&input,n));
            for(unsigned k=0;k<20;++k) {
                auto bad=input;
                bad.dma^=1u<<k;
                check(bool(window_ready(&bad,n))==(k%4==0));
                ++events;
            }
            for(unsigned k=0;k<500;++k) {
                for(auto& x:input.ring)x=0xffff;
                int expected[5]={};
                for(unsigned j=0;j<5;++j) {
                    for(unsigned t=0;t<n;++t) {
                        seed=seed*1664525u+1013904223u;
                        unsigned reading=k==0 ? 4094:k==1 ? 1:1+((seed>>8)%4094);
                        input.ring[(2*j+b)*n+t]=sample(reading);
                        expected[j]+=int(reading)-2048;
                    }
                }
                int a[5],v[5];
                check(!sum_scalar(&input,n,a) && !sum_pairs(&input,n,v));
                check(!std::memcmp(a,expected,sizeof(a)) && !std::memcmp(v,expected,sizeof(v)));
                // Wrong-window fixture selects the poison-filled half.
                input.sequence^=1u;
                check(sum_pairs(&input,n,v)!=0 && !window_ready(&input,n));
                input.sequence^=1u;
                ++changes;
                ++windows;
            }
        }
    }
    std::cout<<"{\"matched_pairs\":"<<matches<<",\"valid_pairs\":"<<legal
             <<",\"ignored_lane_errors\":"<<leaked<<",\"windows\":"<<windows
             <<",\"flags\":"<<events<<",\"wrong_half_detected\":"<<changes<<"}\n";
}
