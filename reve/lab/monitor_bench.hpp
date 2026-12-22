// Verilator harness. Drive external pins only. No private state inspection.
#pragma once
#include "Ve_monitor.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <algorithm>
#include <fstream>

namespace e_bench {
using byte=std::uint8_t;
using lane=std::array<byte,12>;
using frame=std::array<lane,2>;
inline void check(bool ok,const char *detail) {
    if(!ok)throw std::runtime_error(detail);
}
inline void word(lane &a,unsigned i,int value) {
    a[i*2]=byte(unsigned(value)>>8);
    a[i*2+1]=byte(value);
}
inline void seal(frame &a) {
    for(unsigned i=0;i<2;i++) {
        byte s=i?0xa5:0x5a;
        for(unsigned j=0;j<11;j++){
            s^=a[i][j];
            for(unsigned k=0;k<8;k++)s=byte((s<<1)^((s&128)?7:0));
        }
        a[i][11]=s;
    }
}
inline frame sample(unsigned id, int angle=0) {
    frame packet{};
    for(unsigned i=0;i<2;i++) {
        word(packet[i],0,int(id));
        word(packet[i],1,angle);
        word(packet[i],2,4500);
        word(packet[i],3,-1800);
        word(packet[i],4,i?3103:-2700);
        packet[i][10]=i?0x50:0xa0;
    }
    seal(packet);
    return packet;
}
inline void invert(frame &packet,unsigned i) {
    check(i<192,"corruption index");
    packet[i/96][i%96/8]^=byte(128U>>(i%8));
}
struct Decision {unsigned flags,cause;int stop;bool running;};
struct Stimulus {
    int ack=-1; // tick during this period at which the button is pressed
    int loss=-1;
    int echo=8;
    int second=-1;
    int renew=32;
    bool proof=true;
    bool command=true;
    int test=-1;
};
struct Harness {
    Ve_monitor dut;
    unsigned slot;
    std::uint64_t clocks=0;
    Harness() {reset();}
    void tick() {
        dut.clk=0;dut.eval();dut.clk=1;dut.eval();clocks++;
    }
    void reset() {
        dut.reset=1;dut.hard_ok=0;dut.proof=0;dut.ack=0;dut.consent=0;
        dut.marker=0;dut.driving=0;dut.watching=0;dut.renew=0;dut.test_start=0;
        for(unsigned i=0;i<4;i++)tick();
        check(!dut.permit && !dut.reason && !dut.sclk && dut.ss_n,"reset");
        dut.reset=0;dut.hard_ok=1;
        slot=0;
    }
    void immediate() {
        // No rising clock, independent inhibit asserts and clears.
        dut.hard_ok=0;dut.eval();check(!dut.permit,"asynchronous stop");
        dut.hard_ok=1;dut.eval();check(!dut.permit,"chain reopening");
    }
    Decision step(const frame &packet,const Stimulus &s={}) {
        Decision q{};q.stop=-1;
        dut.proof=s.proof;
        dut.consent=s.command;
        unsigned index=0;
        bool prior=dut.permit;
        for(int i=0;i<400;i++) {
            if(i==s.loss)immediate();
            dut.renew=s.renew==-2 || i==s.renew;
            dut.ack=s.ack>=0 && i>=s.ack;
            dut.test_start=s.test==-2 || i==s.test;
            dut.marker=(s.echo>=0 && i>=s.echo && i<s.echo+3) ||
                       (s.second>=0 && i>=s.second && i<s.second+3);
            if(!dut.ss_n && !dut.sclk && index<96) {
                unsigned bit=7-index%8;
                dut.driving=(packet[0][index/8]>>bit)&1;
                dut.watching=(packet[1][index/8]>>bit)&1;
            }
            tick();
            check(dut.ss_n==(i<119 || i>=312),"unexpected select");
            check(dut.sclk==(i>=120 && i<312 && !(i%2)),"unexpected edge");
            check(dut.trigger==(i==399),"period marker");
            check(dut.sample==(i==317),"decision deadline");
            if(dut.sclk)index++;
            if(dut.sample)q.flags=dut.trace_flags;
            if(!prior && dut.permit)check(i==399,"enable away from boundary");
            if(prior && !dut.permit)q.stop=i;
            prior=dut.permit;
        }
        slot++;
        check(index==96,"bit count");
        q.cause=dut.reason;
        q.running=dut.permit;
        return q;
    }
    Decision pass(const Stimulus &s={}) {return step(sample(slot),s);}
    void boot(bool start=true) {
        reset();
        Stimulus s{};
        for(unsigned i=0;i<49;i++){
            s.proof=i>=2;
            s.test=i==1?5:-1;
            auto q=pass(s);
            check(!q.running && !q.cause && !q.flags,"unexpected initial vote");
            check(dut.eligible==(i==48),"history count");
        }
        if(start){
            s.ack=250;
            auto q=pass(s);
            check(q.running && !q.cause,"manual enable");
        }
    }
};
}
