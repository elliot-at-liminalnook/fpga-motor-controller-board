#pragma once
#include "pacing.h"
#include "../network/discipline.hpp"

// Time advances in executed processor clocks. Logical trajectory indices
// advance once per frame. The monitor has its own 77.5 MHz counter.
struct Correction {
    sync_test::Discipline source{3,1,0};
    int mode=0,fault=0;
    int actual=0,total=0,prior=0,order=0,cut_error=0;
    unsigned expected=STEADY_CODE;
    unsigned history[33]{};
    static unsigned stamp(int clocks) {
        return 0xfff00000u+unsigned(std::lround(clocks*(77.5/168.)));
    }
    void setup() {
        require(bool(std::cin>>mode>>fault) && mode>=0 && mode<=5 &&
                fault>=0 && fault<=6,"clock drive");
        for(int j=-31;j<=0;++j)history[j+32]=stamp(8400*j);
    }
    static unsigned encode(int by) {
        return by==0?STEADY_CODE:by==4?LONG_CODE:by==-4?SHORT_CODE:0u;
    }
    void step(int k) {
        prior=actual;
        total+=actual;
        expected=encode(order);
        if(fault==1)expected=STEADY_CODE; // old fixed-period contract
        if(k==245) {
            if(fault==2)expected^=1u<<24;
            if(fault==3)expected=encode(order==4?-4:4);
            if(fault==4)cut_error=1;
            if(fault==5)expected=0;
        } else cut_error=0;
        if(k%20==0) {
            int epoch=k/20;
            int drift=mode==4?16:mode==5?-16:0;
            int jitter=(epoch*73+17)%403-201;
            int offset=mode==1?64:mode==2?-64:mode==3?(epoch%2?64:-64):0;
            // Modes 1 to 3 force extreme legal plans. Only 4 and 5
            // exercise the marker detector and its correction feedback.
            if(mode>=4) {
                unsigned reference=0xffff0000u+unsigned(k*8400);
                sync_test::Marker mark{reference+unsigned(drift*epoch+jitter),7,1200,3,
                                      std::uint64_t(1+epoch)};
                bool ok=source.load(reference+unsigned(total),mark);
                require(ok || (k>=260 && fault==6),"lost clock");
            } else source.trim.units=offset/4;
        }
        order=source.trim.at(k%20);
        actual=order;
        if(k==244 && fault==6)actual=(order==4)?0:4;
        history[unsigned(k+33)%33]=stamp((k+1)*8400+total+actual);
    }
    unsigned at(int k) const {return history[unsigned(k+32)%33];}
};
