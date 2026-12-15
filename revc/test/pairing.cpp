#include "../m4/pairing.h"
#include <iostream>
#include <algorithm>
#include <stdexcept>
#include <cstdint>
#include <cstring>

// Physical edges are generated from an absolute count and time origin.
// The independent clock and buffer wrap in many of these cases.
namespace pairing {
constexpr unsigned beginning=0xffffc020u;
constexpr unsigned origin_slot=62;
inline unsigned slot(unsigned i) {return (origin_slot+i)%RING_SIZE;}
inline void check(bool ok,const char* reason) {
    if(!ok)throw std::runtime_error(reason);
}
struct Train {
    unsigned first,pitch;
    int sign;
    unsigned before(unsigned t) const {
        return t<first ? 0 : (t-first)/pitch+1;
    }
    unsigned position(unsigned n) const {
        return unsigned(4093+sign*int(n))%4096u;
    }
    Reader start() const {
        Reader p{};
        p.at=slot(0);
        edge_start(&p.tracker,beginning,position(0));
        return p;
    }
    CapturePacket frame(unsigned end,unsigned time_seen,unsigned count_seen,unsigned read) const {
        CapturePacket x{};
        x.now=beginning+end;
        x.early=x.now+40;x.late=x.now+64;
        x.good=1;
        x.snapshot=position(before(end+read));
        auto a=before(end+time_seen),b=before(end+count_seen);
        x.stamp_head=slot(a);
        x.count_head=slot(b);
        for(unsigned j=before(end-EDGE_TICKS);j<std::max(a,b);++j) {
            if(j<a)x.stamps[slot(j)]=beginning+first+j*pitch;
            if(j<b)x.counts[slot(j)]=position(j+1);
        }
        return x;
    }
    void verify(const Reader& p,const Decoded& y,unsigned end) const {
        check(!y.check && !p.tracker.fault && y.velocity.status<=EDGE_OK,"false capture stop");
        check(y.angle==position(before(end-MID_AGE)),"wrong midpoint");
        unsigned n=before(end);
        check(p.at==slot(n) && p.tracker.last_count==position(n),"wrong cutoff");
        check(y.records==n-before(end-EDGE_TICKS),"missing edges");
        if(n>=5 && 4*pitch<=EDGE_TRACK) {
            check(y.velocity.status==EDGE_OK && y.velocity.span==sign*int(4*pitch)
                  && y.velocity.age==end-first-(n-1)*pitch,"wrong speed");
        }
    }
};

template<class Core>
void damage(Core& core) {
    Train source{1200,2600,1};
    Decoded y{};
    unsigned t=EDGE_TICKS;
    for(unsigned bad=0;bad<18;++bad) {
        auto p=source.start();
        auto x=source.frame(t,200,200,52);
        check(x.stamp_head==slot(3),"damage origin");
        switch(bad) {
            case 0:x.good=0;break;
            case 1:x.snapshot=4096;break;
            case 2:x.stamp_head=65;break;
            case 3:x.stamp_head=slot(2);break;
            case 4:x.count_head=slot(2);break;
            case 5:x.stamp_head=x.count_head=slot(2);break;
            case 6:x.stamps[slot(1)]=x.stamps[slot(0)];break;
            case 7:x.stamps[slot(2)]=x.now+500;break;
            case 8:x.counts[slot(0)]=4096;break;
            case 9:x.counts[slot(2)]=x.counts[slot(1)];break;
            case 10:x.early=x.now;break;
            case 11:x.late=x.now+96;break;
            case 12:x.late=x.early-1;break;
            case 13:x.count_head=slot(1);break;
            case 14:x.stamp_head=x.count_head=slot(32);break;
            case 15:x.now+=1;break;
            case 16:x.snapshot^=8;break;
            case 17:x.stamps[slot(0)]=beginning;break;
        }
        core(x,p,y);
        check(y.velocity.status>=EDGE_MISSING && y.velocity.span==EDGE_BAD,"undetected damage");
        auto old=y.velocity.status;
        x=source.frame(t,200,200,52);
        core(x,p,y);
        check(y.velocity.status==old && y.velocity.span==EDGE_BAD,"lost cause");
    }
    // A simultaneous freeze of the source and the independent register
    // resembles zero motion. A single timestamp shift can change angle at
    // the exact sampling boundary even with an accurate final position.
    auto p=source.start();
    auto x=source.frame(t,200,200,52);
    x.stamp_head=x.count_head=slot(0);
    x.snapshot=source.position(0);
    core(x,p,y);
    check(!y.check && y.velocity.status==EDGE_WAIT && p.tracker.last_count!=source.position(3),
          "missed common freeze case changed");
    Train near{EDGE_TICKS-MID_AGE,2600,1};
    p=near.start();x=near.frame(t,200,200,52);
    x.stamps[slot(0)]++;
    core(x,p,y);
    check(!y.check && !p.tracker.fault && y.angle!=near.position(1),"midpoint ambiguity changed");
}

#ifndef PAIRING_ARM
struct Host {
    void operator()(const CapturePacket& x,Reader& p,Decoded& y) const {reconstruct(&x,&p,&y);}
};
void exercise() {
    Host cpu;
    unsigned total=0,ambiguous=0,asynchronous=0;
    for(unsigned pitch:{350,361,481,669,1342,2275,3521,8400,12700,28700}) {
        for(int d:{-1,1}) {
            for(unsigned phase=1;phase<=std::min(8400u,pitch);++phase) {
                Train train{phase,pitch,d};
                for(unsigned arrival:{150,360}) {
                    auto p=train.start();
                    for(unsigned k=1;k<=12;++k) {
                        unsigned end=k*EDGE_TICKS;
                        auto x=train.frame(end,arrival,510-arrival,(k%3==0 ? 32u:k%3==1 ? 52u:72u));
                        Decoded y{};
                        cpu(x,p,y);
                        train.verify(p,y,end);
                        ++total;
                        ambiguous+=y.ambiguous;
                        asynchronous+=x.count_head!=x.stamp_head;
                    }
                }
            }
        }
    }
    damage(cpu);
    std::cout<<"{\"snapshots\":"<<total<<",\"separate_heads\":"<<asynchronous
             <<",\"read_overlap\":"<<ambiguous<<",\"detected\":18,\"missed\":2}\n";
}
#endif
} // namespace pairing
#ifndef PAIRING_ARM
int main(){pairing::exercise();}
#endif
