// Independent binary polynomial division, then real receiver logic.
// Published RLS E201D02 issue 03 pp. 3, 5 and 6 supply external examples.
#include "../m4/biss.h"
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>

static unsigned division(uint64_t input) {
    uint64_t code=input<<6;
    for(int bit=63;bit>=6;--bit)
        if(code>>bit&1u)code^=uint64_t(0x43u)<<(bit-6);
    return unsigned(code)^63;
}

static uint64_t stream(unsigned angle,unsigned status) {
    uint64_t m=(angle<<2)|status;
    return (uint64_t(0xc001)<<32)|(m<<11)|(division(m)<<5);
}
static BissWords packet(uint64_t raw) {
    return {unsigned(raw>>32),unsigned(raw>>16)&65535u,unsigned(raw)&65535u};
}

int main() {
    assert(division((1579271ull<<2)|3)==0x3du);
    assert(division(((1ull<<19|275096ull)<<2)|3)==0x1cu);
    assert(division((275087ull<<2)|3)==0x33u);
    unsigned packets=0,warnings=0,errors=0,miss=0,hits=0;
    BissResult r{};
    for(unsigned pos=0;pos<262144;pos++)for(unsigned state=0;state<4;state++) {
        BissWords w=packet(stream(pos,state));
        unsigned result=biss_read(&w,&r);
        packets++;
        if(state&2) {
            assert(!result && r.position==pos);
            assert(r.angle==(unsigned(std::round(7.*pos/4.))&65535));
            assert(r.warning==1u-(state&1u));
            warnings+=r.warning;
        } else {
            assert(result==BISS_ERROR && !r.position && !r.angle && !r.warning);
            errors++;
        }
    }
    uint64_t good=stream(132873,3);
    for(int a=0;a<48;++a)for(int b=a;b<48;++b) {
        uint64_t value=good^(1ull<<a);
        if(a!=b)value^=1ull<<b;
        auto w=packet(value);
        assert(biss_read(&w,&r)!=0 && !r.angle && !r.position && !r.warning);
        hits++;
    }
    for(int a=0;a<48;++a)for(int b=a+1;b<48;++b)for(int c=b+1;c<48;++c) {
        auto w=packet(good^(1ull<<a)^(1ull<<b)^(1ull<<c));
        if(!biss_read(&w,&r))miss++;
        else hits++;
    }
    assert(miss>0);
    for(unsigned v=0;v<3;++v) {
        BissWords w=packet(good);
        if(v==0)w.first+=65536;
        else if(v==1)w.middle+=65536;
        else w.last+=65536;
        assert(biss_read(&w,&r)==BISS_HEADER);
    }
    std::cout<<"{\"positions_status\":"<<packets<<",\"warning_only\":"<<warnings
             <<",\"invalid_status\":"<<errors<<",\"detected\":"<<hits
             <<",\"missed_three_bit\":"<<miss<<",\"missed_single_double\":0}\n";
}
