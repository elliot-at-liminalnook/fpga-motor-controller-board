#include "../m4/edges.h"
#include "../m4/step.c"
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <cstdint>
#include <limits>
#include <array>

static unsigned calls=0,snapshots=0,slow=0,moving=0;
static void check(bool ok,const char* reason) {
    ++calls;
    if(!ok)throw std::logic_error(reason);
}

struct Feed {
    EdgeHistory h{};
    Estimate out{};
    FrameEdges f{};
    Feed(unsigned timestamp=0,unsigned at=0) {
        edge_start(&h,timestamp,at);
        f.confirmed=1;
        f.now=timestamp+EDGE_TICKS;
        f.position=at;
    }
    void append(unsigned when,int direction) {
        check(f.used<EDGE_CAPACITY,"buffer full");
        f.position=(f.position+direction)&4095u;
        f.edges[f.used++]={f.now-EDGE_TICKS+when,f.position};
    }
    void apply() {
        collect_edges(&h,&f,&out);
        f.now+=EDGE_TICKS;
        f.used=0;
        ++snapshots;
    }
};
static unsigned legacy(int period,unsigned age) {
    Settings s{};
    s.span=80.f;s.units=80.f/(7.f*1638.4f);s.inverse_bus=1.f/48;
    s.cap_A=60.f;s.n=7;s.half=1400;s.timer=1;
    History h{};
    Measurements in{};
    in.ready=31;in.sequence=1;in.enable=1;in.timed_span=period;in.age=age;
    for(auto& group:in.raw)for(auto& x:group)x=2048;
    Result r{};
    current_step(&s,&in,&h,&r);
    return r.stop;
}

static void regular(unsigned pitch,int sense,unsigned origin) {
    Feed a(origin,sense<0 ? 1:4093);
    unsigned next=pitch,number=0;
    for(unsigned k=0;k<=7*pitch/EDGE_TICKS+2;++k) {
        while(next<=EDGE_TICKS) {
            a.append(next,sense);next+=pitch;++number;
        }
        next-=EDGE_TICKS;
        a.apply();
        check(a.h.fault==0,"false stop on constant speed");
        if(number<5 || pitch>EDGE_TRACK) {
            check(a.out.span==0 && a.out.status==EDGE_WAIT,"warming up");
        } else if(4*pitch>EDGE_TRACK) {
            check(a.out.span==0 && a.out.status==EDGE_SLOW,"long but valid span");
            ++slow;
        } else {
            check(a.out.span==int(4*pitch)*sense && a.out.age==pitch-next &&
                  a.out.status==EDGE_OK,"speed or age");
            ++moving;
        }
        check(!legacy(a.out.span,a.out.age),"velocity interface");
    }
}
static Feed quick() {
    Feed f(0xffffff00u,4093);
    for(unsigned t=4250;t<=8250;t+=1000)f.append(t,1);
    f.apply();
    check(f.out.status==EDGE_OK && f.out.span==4000 && f.out.age==150,"setup");
    return f;
}

int main() {
    static_assert(sizeof(unsigned)==4 && sizeof(int)==4);
    for(int p:{805340,840000,840001,1288544,1030835,EDGE_BAD})
        check(legacy(p,0)==(p>840000 ? 32u:0u),"old measurement range");
    for(unsigned pitch:{410u,430u,475u,900u,1650u,2400u,7933u,7934u,8400u,12800u,
                        18400u,210000u,210001u,257709u,322136u,644272u,840000u,840001u}) {
        for(int sense:{-1,1})for(unsigned origin:{0u,0xffffe000u,0xfffe1973u})
            regular(pitch,sense,origin);
    }
    for(int mutation=0;mutation<13;++mutation) {
        Feed f=quick();
        unsigned flag=0;
        if(mutation!=0)f.append(850,1);
        switch(mutation) {
        case 0:flag=EDGE_PACE;break;
        case 1:f.f.confirmed=0;flag=EDGE_MISSING;break;
        case 2:f.f.edges[0].position=5;flag=EDGE_STEP;break;
        case 3:f.f.now++;flag=EDGE_MISSING;break;
        case 4:f.f.used=25;flag=EDGE_MISSING;break;
        case 5:f.f.edges[0].stamp-=850;flag=EDGE_ORDER;break;
        case 6:f.append(850,1);flag=EDGE_ORDER;break;
        case 7:f.f.edges[0].stamp+=9000;flag=EDGE_ORDER;break;
        case 8:f.f.edges[0].stamp+=1015;flag=EDGE_PACE;break;
        case 9:f.f.edges[0].stamp-=515;flag=EDGE_PACE;break;
        case 10:f.f.edges[0].position=(f.h.last_count-1u)&4095u;flag=EDGE_PACE;break;
        case 11:f.f.position^=1;flag=EDGE_STEP;break;
        case 12:f.f.position=4096;flag=EDGE_MISSING;break;
        }
        f.apply();
        check(f.out.status==flag && f.out.span==EDGE_BAD && legacy(f.out.span,0)==32u,
             "injected capture failure");
        f.apply();check(f.out.status==flag,"first failure lost");
    }
    for(unsigned interval:{486u,2014u}) {
        Feed f=quick();
        // The two exact timing boundaries are inclusive. Fill the rest
        // of the frame so the test is not also a loss of edges.
        for(unsigned t=interval-150;t<=EDGE_TICKS;t+=1000)f.append(t,1);
        f.apply();
        check(f.out.status==EDGE_OK,"edge boundary");
    }
    Feed reverse;
    reverse.append(100,1);reverse.append(4000,-1);reverse.apply();
    check(reverse.h.filled==1 && reverse.out.status==EDGE_WAIT,"direction reset");
    Feed fast;
    for(unsigned t=100;t<=1100;t+=250)fast.append(t,1);
    fast.apply();
    check(fast.h.fault==EDGE_RANGE,"implausible speed");
    check(legacy(31733,15880)==0 && legacy(31733,15881)==32,"fast expiry");
    std::cout<<"{\"checks\":"<<calls<<",\"snapshots\":"<<snapshots
             <<",\"usable\":"<<moving<<",\"slow\":"<<slow
             <<",\"bad_examples\":13,\"regular_streams\":108}\n";
}
