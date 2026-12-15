#pragma once
#include "route.hpp"
#include "../m0/intention.c"

// Single-writer model. External checks supply monotonic time, start
// authorization, clock health and a freshly provisioned group context.
// No assumption that acceptance here commits a different joint.
namespace transport {
struct Safety {
    struct Table {
        Proposal point{};
        u64 due=0;
    };
    Binding binding{};
    Table banks[3]{};
    u64 expected=0,next_tick=0;
    u32 sequence=1;
    int last[4]{};
    bool stopped=false;
    unsigned missed=0,declined=0,published=0;
    int allowed=0;

    Safety(Binding b,u64 first):binding(b),expected(first),next_tick(first) {
        for(unsigned j=0;j<256;++j) {
            unsigned v=j;
            for(int k=0;k<8;++k)v=(v>>1)^((0u-(v&1u))&0xedb88320u);
            binding.table[j]=v;
        }
        stopped=!first || first%interval || !Axis::addable(first,lease) || b.index>=4;
    }
    void inhibit(){stopped=true;allowed=0;}
    template<class Decoder>
    bool propose(const byte* data,unsigned size,unsigned errors,u64 now,Decoder&& decode) {
        if(stopped || !sequence || !Axis::addable(expected,interval) || !data || size!=48) {
            ++declined;return false;
        }
        Delivery d{};
        d.size=size;d.errors=errors;d.now0=u32(now);d.now1=u32(now>>32);
        d.due0=u32(expected);d.due1=u32(expected>>32);
        d.sequence=sequence;
        std::copy_n(data,48,d.wire);
        std::copy_n(last,4,d.previous);
        Proposal result=decode(d,binding);
        if(result.reject || result.ready!=sequence || stopped) {
            ++declined;return false;
        }
        // Publish as one completed object in the single-thread test.
        banks[(expected/interval)%3]={result,expected};
        std::copy_n(result.next,4,last);
        ++published;
        expected+=interval;++sequence;
        return true;
    }
    void apply(u64 now,bool healthy) {
        if(!healthy || stopped || now!=next_tick || now%50 || !Axis::addable(now,interval)) {inhibit();return;}
        next_tick+=50;
        u64 index=now/interval+1;
        const auto& table=banks[index%3];
        if(table.due!=index*interval || !table.point.ready || table.point.reject) {
            ++missed;inhibit();return;
        }
        allowed=table.point.row[(now%interval)/50];
    }
};
}
