#include "../network/permit.hpp"
#include <cassert>
#include <iostream>
#include <limits>
using namespace transport;

// Isolate bank lifetime from wire checks. The actual wire decoder has
// its own corrupt-packet corpus and executes in the moving drive.
int main() {
    constexpr u64 start=4294962000;
    byte bytes[48]={};
    Binding b{};
    auto fake=[](const Delivery& d,const Binding&)->Proposal {
        Proposal out{};
        out.ready=d.sequence;
        for(int j=0;j<20;++j)out.row[j]=int(out.ready)*20+j;
        return out;
    };
    Safety bank(b,start);
    for(unsigned j=0;j<2;++j)
        assert(bank.propose(bytes,48,0,start-2000+1000*j,fake));
    for(unsigned k=0;k<2000;++k) {
        u64 now=start+k*50;
        bank.apply(now,true);
        assert(!bank.stopped && bank.allowed==40+(int)k);
        if(!(k%20))assert(bank.propose(bytes,48,0,now,fake));
    }
    assert(bank.published==102 && bank.sequence==103);
    // The previous 100 tables must never grant a further 50 us.
    for(unsigned k=2000;k<2020;++k) {
        bank.apply(start+k*50,true);
        assert(!bank.stopped && bank.allowed==40+(int)k);
    }
    bank.apply(start+2020*50,true);
    assert(bank.missed==1 && bank.stopped && !bank.allowed);
    assert(!bank.propose(bytes,48,0,start+2020*50,fake));
    assert(Safety(b,0).stopped && Safety(b,start+1).stopped);
    assert(Safety(b,std::numeric_limits<u64>::max()/1000*1000).stopped);
    Binding bad=b;
    bad.index=4;
    assert(Safety(bad,start).stopped);
    Safety pending(b,start);
    assert(!pending.propose(nullptr,48,0,start-2000,fake));
    assert(!pending.propose(bytes,47,0,start-2000,fake));
    assert(!pending.propose(bytes,48,0,start-2000,[](auto&,auto&){return Proposal{};}));
    assert(!pending.propose(bytes,48,0,start-2000,[&](auto& x,auto& y){
        pending.inhibit();return fake(x,y);}));
    assert(pending.published==0 && pending.declined==4 && pending.expected==start);
    for(int trouble=0;trouble<5;++trouble) {
        Safety s(b,start);
        for(int j=0;j<2;++j)
            assert(s.propose(bytes,48,0,start-2000+1000*j,fake));
        s.apply(start,true);
        assert(s.allowed==40 && !s.stopped);
        s.apply(start+u64((trouble==0)?0:(trouble==1)?100:(trouble==2)?49:(trouble==3)?51:50),
                trouble!=4);
        assert(s.stopped && !s.allowed);
        s.apply(start+100,true);
        assert(s.stopped && !s.allowed);
    }
    // A wrapped sequence needs a fresh binding.
    Safety wrap(b,start);
    wrap.sequence=~u32(0);
    assert(wrap.propose(bytes,48,0,start-2000,[](auto& d,auto&){
        Proposal p{};p.ready=d.sequence;return p;}));
    assert(!wrap.propose(bytes,48,0,start-1000,fake));
    std::cout<<R"({"valid_ticks":2020,"on_time_points":102,"bad_epochs":5,"rejected_publications":4})";
}
