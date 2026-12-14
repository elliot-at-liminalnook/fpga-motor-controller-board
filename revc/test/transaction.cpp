// Exercise 48 independent copies of each directional lane, with a common
// signed accounting model. No assumption of prompt grant or receipt delivery.
#include "Vtransaction.h"
#include <memory>
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <vector>
#include <algorithm>
#include <string>

static uint32_t state=0xa1b3c787u;
static uint32_t random_word() {
    state^=state<<13;state^=state>>17;state^=state<<5;
    return state;
}
static unsigned changes=0, drops=0, old_receipts=0, delayed=0, stops=0, rejects=0;
static unsigned max_over=0, trials=0, total_edges=0, never=0;
#define CHECK(x) do { if (!(x)) {fprintf(stderr,"check line %d %s\n",__LINE__,#x);exit(2);} } while(0)

struct Lane {
    Vtransaction x;
    unsigned physical=0;
    void edge() {
        x.clk=0;
        x.eval();
        if(x.accepted) ++changes;
        x.clk=1;
        x.eval();
        x.clk=0;
        x.eval();
        ++total_edges;
    }
    void reset(bool revoke=false) {
        physical=0;
        x.request=x.ack=x.delivery=x.verified=0;
        x.stop=revoke;
        x.reset=1;
        edge();
        x.reset=0;
        x.stop=0;
        x.eval();
        CHECK(x.blocked==revoke);
        CHECK(!x.level && !x.held && !x.pending);
    }
    void tick(unsigned room,unsigned demand,bool inhibit,bool no_reply=false,bool rapid=false) {
        const unsigned arrival=random_word();
        const unsigned report=random_word();
        bool stale=(arrival%9)==2 && !rapid;
        bool stale_ack=(report%11)==4 && !rapid;
        x.stop=inhibit;
        x.request=!x.blocked;
        x.want=demand;
        x.room=room;
        x.delivery=rapid || arrival%4!=0;
        x.match=rapid || arrival%8!=1;
        x.received=stale? (x.applied? x.applied-1:0):x.sent;
        x.data_word=(stale || !x.match)?(arrival&4095):x.issued;
        x.ack=!no_reply && (rapid || report%3!=1);
        x.receipt=stale_ack?(x.applied?x.applied-1:0):x.applied;
        x.verified=physical<=x.level;
        if(!x.delivery || !x.ack) ++drops;
        if(stale_ack && x.ack) ++old_receipts;
        bool blocked=x.blocked;
        bool pending=x.pending;
        unsigned sent=x.sent;
        unsigned applied=x.applied;
        if(!x.verified && x.pending) ++delayed;
        if(room<demand && !pending) ++rejects;
        if(inhibit && !blocked) ++stops;
        edge();
        if(!x.match || stale) CHECK(x.applied==applied);
        if(pending) CHECK(x.sent==sent);
        if(inhibit || blocked) CHECK(x.blocked && !x.level);
        // An increase can be drawn immediately. Reduction has arbitrary delay.
        physical=std::max(physical,(unsigned)x.level);
        if(rapid || random_word()%5==2) physical=x.level;
        CHECK(physical<=x.held && x.level<=x.held);
        CHECK(x.applied<=x.sent);
    }
};
using Bank=std::vector<std::unique_ptr<Lane>>;
static unsigned sum(const Bank& b,bool physical=false) {
    unsigned v=0;
    for(auto& p:b) v+=physical?p->physical:p->x.held;
    return v;
}
int main(int argc,char** argv) {
    Verilated::commandArgs(argc,argv);
    Lane fault;
    fault.reset(true);
    fault.tick(4095,4095,false,false,true);
    CHECK(fault.x.blocked && !fault.x.level);
    // Never release a full grant when an acknowledgement disappears,
    // even after the local branch has visibly stopped drawing.
    fault.reset();
    for(unsigned i=0;i<4;i++) fault.tick(1200,1200,false,false,true);
    CHECK(fault.physical==1200 && fault.x.held==1200 && !fault.x.pending);
    for(unsigned i=0;i<100;i++) {
        fault.tick(1200,0,false,true,true);
        CHECK(fault.x.held==1200);
    }
    CHECK(!fault.physical && fault.x.pending);
    ++never;
    fault.tick(1200,0,false,false,true);
    CHECK(!fault.x.pending && fault.x.held==0);
    Bank b[2];
    for(auto& bank:b) for(int i=0;i<48;i++) bank.push_back(std::make_unique<Lane>());
    unsigned peak[2]={};
    const unsigned cap[2]={2400,640}; // 300 A delivery and 80 A return example, 1/8 A quanta
    unsigned accepted_before=changes;
    for(int session=0;session<24;session++) {
        for(auto& bank:b) for(auto& p:bank) p->reset();
        for(int t=0;t<3200;t++) {
            for(int dir=0;dir<2;dir++) {
                auto& bank=b[dir];
                auto& p=bank[(t*17)%48];
                unsigned room=cap[dir]-(sum(bank)-p->x.held);
                CHECK(room<=cap[dir]);
                unsigned request=(random_word()%(dir?60:180));
                if((t/48)%7==0) request=0;
                p->tick(room,request,random_word()%110==0);
                unsigned book=sum(bank),physical=sum(bank,true);
                CHECK(physical<=book && book<=cap[dir]);
                peak[dir]=std::max(peak[dir],book);
                if(physical>cap[dir]) max_over=std::max(max_over,physical-cap[dir]);
                ++trials;
            }
        }
    }
    CHECK(peak[0]==cap[0] && peak[1]==cap[1]);
    CHECK(changes-accepted_before>10000 && old_receipts>1000 && delayed>500 && stops>100);
    printf("{\"sessions\":24,\"lanes_per_direction\":48,\"updates\":%u,"
           "\"edges\":%u,\"changes\":%u,\"dropped\":%u,\"stale_receipts\":%u,"
           "\"delayed_decay\":%u,\"revoked\":%u,\"above_room\":%u,"
           "\"max_excess_quanta\":%u,\"missing_ack\":%u,\"peak_draw\":%u,\"peak_return\":%u}\n",
           trials,total_edges,changes,drops,old_receipts,delayed,stops,rejects,max_over,never,peak[0],peak[1]);
}
