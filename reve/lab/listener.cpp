// Actively exercise the complete independent veto. The two current
// packets are known-good stimuli except during explicit injection.
#include "Ve_listener.h"
#include "tap_pins.hpp"
#include <tuple>

namespace ep {
using Packet=std::array<byte,12>;
inline Packet frame(unsigned id,bool copy) {
    Packet p{};
    int words[]={int(id),0,4500,-1800,copy?3103:-2700};
    for(int i=0;i<5;i++){
        auto v=std::uint16_t(words[i]);
        p[2*i]=byte(v>>8);
        p[2*i+1]=byte(v);
    }
    p[10]=copy?0x50:0xa0;
    int value=copy?0xa5:0x5a;
    for(int i=0;i<11;i++){
        value^=p[i];
        for(int j=0;j<8;j++)value=((value<<1)^((value&128)?7:0))&255;
    }
    p[11]=byte(value);
    return p;
}
inline int bit(const Packet& p,int t) {
    if(t<120 || t>=312)return 0;
    t=(t-120)/2;
    return (p[t/8]>>(7-t%8))&1;
}

struct Trial {
    Ve_listener unit,unread;
    Pins wave;
    auto guarded(Ve_listener& x){
        return std::make_tuple(x.permit,x.eligible,x.reason,x.sample,x.trigger,x.ss_n,x.sclk);
    }
    void cycle(){
        unread.rx=0;unread.offer=0;unread.identity=0;unread.idle=0;
        step(unread);step(unit);
        need(guarded(unit)==guarded(unread),"reader interference");
    }
    void reset(int kind){
        for(auto* x:{&unit,&unread}){
            x->reset=1;x->reader=kind;x->hard_ok=0;
            x->outgoing=0;x->level=1;x->qa=0;x->qb=0;
            x->ack=0;x->proof=0;x->test_start=0;
            x->renew=0;x->consent=0;
        }
        for(int j=0;j<5;j++)cycle();
        need(!unit.reason && !unit.permit,"reset inhibit");
        unit.reset=0;unread.reset=0;
    }
    void run(int kind,int fault,bool manual=true) {
        reset(kind);
        int last=0,stop=-1,start=-1,replies=0,reason=-1;
        for(int i=0;i<48;i++){
            bool move=fault==1 || fault==2 || fault==3 || fault==6 || fault==12;
            int direction=fault==6?-1:1;
            int count=move?i*2*direction:0;
            int code=move?i:0;
            if(fault==2 || fault==3 || fault==6)code=std::min(19,code);
            if(fault==3)count=std::min(38,count);
            if(fault==12)code=code%3;
            auto data=seal(kind,4*code);
            if(i==20 && fault==4)data[0]^=32;
            wave.prepare(kind,data,.42,1.0,-1.,(i==20 && fault==7)?4:0);
            wave.optical(last,count,kind==0?200:kind==1?600:1000);
            if(i==20 && fault==5)std::fill(wave.gray.begin()+100,wave.gray.end(),3);
            last=count;
            for(int s=0;s<3;s++) {
                const int k=3*i+s;
                auto main=frame(k,false),copy=frame(k,true);
                if(fault==10 && k==60)copy[3]^=1;
                for(int t=0;t<400;t++){
                    int now=400*k+t;
                    for(auto *x:{&unit,&unread}){
                        wave.drive(*x,400*s+t);
                        x->hard_ok=!(fault==9 && now==24057);
                        x->marker=t>=8 && t<=10;
                        x->proof=k>=2 && !(fault==8 && k==60);
                        x->ack=manual && (k==49 || k==130) && t>=250;
                        x->consent=1;
                        x->test_start=(k==1 || k==61) && t==5 && (k==1 || fault==8);
                        x->renew=t==32 && (k%60==0 || k==2 || k==62);
                        x->driving=bit(main,t);x->watching=bit(copy,t);
                        if(fault==11 && k>=60)x->reader=(kind+1)%3;
                    }
                    unit.identity=k==0 && t<32 && t%5==2;
                    unit.rx=now%13<8;
                    unit.offer=k%11<8;
                    unit.idle=now%47<9;
                    if(fault==9 && now==24057) {
                        unit.eval();unread.eval();
                        need(!unit.permit && !unread.permit,"hardware input must clear without a clock");
                    }
                    cycle();
                    if(unit.valid)replies++;
                    if(unit.reason && reason<0)reason=now;
                    if(unit.permit){
                        if(start<0)start=now;
                        if(fault!=8)need(stop<0,"uncommanded restart");
                    } else if(start>=0 && stop<0)stop=now;
                }
            }
        }
        need(start==(manual?19999:-1),"initial permission");
        if(manual){
            bool detected=fault>=2 && fault!=3 && fault!=12;
            need((stop>=0)==detected,"wrong withdrawal");
            if(fault==2 || fault==6)need(stop==27599,"travel phase");
            if(fault==4 || fault==5 || fault==7 || fault==11)
                need(stop>=24000 && stop<25200 && reason==stop,"bad local frame timing");
            if(fault==9)need(stop==24057,"hard veto");
            if(fault==10)need(stop==24318,"original voter");
        }
        std::cout<<kind<<","<<fault<<","<<manual<<","<<start<<","<<stop<<","
                 <<reason<<","<<replies<<","<<int(unit.permit)<<"\n";
    }
};
}

int main(){
    try {
        std::cout<<"profile,injection,manual,first,stop,reason,tx_clocks,enabled_at_end\n";
        ep::Trial runner;
        for(int k=0;k<3;k++) {
            for(int fault=0;fault<=12;fault++)runner.run(k,fault);
            runner.run(k,0,false);
        }
    } catch(const std::exception& x) {
        std::cerr<<x.what()<<"\n";
        return 1;
    }
    return 0;
}
