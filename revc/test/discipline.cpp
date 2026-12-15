#include "../network/discipline.hpp"
#include <cassert>
#include <iostream>
#include <limits>
#include <cstdlib>
using namespace sync_test;

int main() {
    constexpr Count ref=~Count(0)-50;
    Marker first{ref,healthy,1200,1,1};
    int total=0;
    for(int target=-max_error-1;target<=max_error+1;++target) {
        for(int shift:{-120,0,124}) {
            auto stamp=first;
            stamp.edge+=Count(target-shift);
            Discipline d(1,1,shift);
            bool legal=std::abs(target)<=max_error;
            assert(d.load(ref,stamp)==legal);
            if(!legal) {assert(d.fault==Risk::phase && !d.ready(1));continue;}
            assert(d.ready(1));
            int sum=0;
            for(int k=0;k<20;++k) {
                int effect=d.trim.at(k);
                assert(effect==0 || std::abs(effect)==4);
                assert((k>=2 && k<18) || !effect);
                sum+=effect;
            }
            assert(sum==d.trim.units*4 && std::abs(sum)<=64);
            if(std::abs(target)<=64)assert(std::abs(target-sum)<=2);
            else assert(sum==(target>0?64:-64));
            assert(d.trim.at(-1)==0 && d.trim.at(20)==0);
            ++total;
        }
    }
    unsigned failures=0;
    for(int damage=0;damage<14;++damage) {
        auto d=Discipline(1,1,0);
        assert(d.load(ref,first));
        auto p=first;
        p.edge+=period;
        ++p.epoch;
        auto local=ref+period;
        if(damage==0)p.status=0;
        if(damage==1)p.status=6;
        if(damage==2)p.uncertainty_ns=1201;
        if(damage==3)++p.session;
        if(damage==4)--p.epoch;
        if(damage==5)++p.epoch;
        if(damage==6)p.edge-=period;
        if(damage==7)++local;
        if(damage==8)p.edge-=481;
        if(damage==9)p.edge+=481;
        if(damage==10)p.status=15;
        if(damage==11)p.edge+=0x80000000u;
        if(damage==12)p.edge+=period;
        if(damage==13)assert(!d.ready(2)); // missing marker at the deadline
        assert(!d.load(local,p) && d.fault!=Risk::none);
        auto reason=d.fault;
        assert(!d.ready(2));
        Marker right{ref+period,healthy,1200,1,2};
        assert(!d.load(ref+period,right) && reason==d.fault && !d.trim.units);
        ++failures;
    }
    for(int delta:{-480,480}) {
        Discipline d(1,1,0);
        assert(d.load(ref,first));
        assert(d.load(ref+period,{ref+period+delta,healthy,1200,1,2}));
    }
    for(int shift:{-132,1,132})assert(Discipline(1,1,shift).fault==Risk::configuration);
    assert(Discipline(1,0,0).fault==Risk::configuration);
    assert(Discipline(0,1,0).fault==Risk::configuration);
    assert(Discipline(1,~std::uint64_t(0),0).fault==Risk::configuration);
    Discipline wrap(1,~std::uint64_t(0)-1,0);
    auto latest=first;latest.epoch=~std::uint64_t(0)-1;
    assert(wrap.load(ref,latest));
    latest.epoch++;latest.edge+=period;
    assert(!wrap.load(ref+period,latest));
    std::cout<<"{\"offsets\":"<<total<<",\"injected\":"<<failures
             <<",\"rollover_and_limit_edges\":2}";
}
