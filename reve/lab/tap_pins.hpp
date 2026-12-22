#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <string>

// Public connector pins only. Half-duplex RS485 modeled as a digital
// echo after a transceiver. Delays in units of the logic clock (24 MHz).
namespace ep {
constexpr int period=1200;
using byte=std::uint8_t;
using Reply=std::array<byte,5>;
inline void need(bool b,const char* detail){
    if(!b)throw std::runtime_error(detail);
}
inline Reply seal(int profile,int angle) {
    Reply p{};
    if(profile==2) {
        p[0]=byte(angle);p[1]=byte(angle>>8);p[2]=71;p[3]=130;
        unsigned crc=0;
        for(int i=0;i<4;i++) {
            crc^=p[i];
            for(int b=0;b<8;b++)crc=((crc<<1)^((crc&128)?7:0))&255;
        }
        p[4]=byte(crc);
    } else {
        int word=(angle&16383);
        word|=(1-__builtin_parity(unsigned(word&0x1555)))<<14;
        word|=(1-__builtin_parity(unsigned(word&0x2aaa)))<<15;
        p[0]=byte(word);p[1]=byte(word>>8);
    }
    return p;
}

struct Pins {
    std::array<byte,period> line,tx,gray;
    void symbol(double t,double width,int x,int stop=1) {
        for(int b=0;b<10;b++) {
            int bit=(b==0)?0:(b==9)?stop:(x>>(b-1))&1;
            int from=std::max(0,int(std::ceil(t+b*width)));
            int to=std::min(period,int(std::ceil(t+(b+1)*width)));
            if(from<to)std::fill(line.begin()+from,line.begin()+to,byte(bit));
        }
    }
    void prepare(unsigned profile,Reply p,double phase=0.,double rate=1.,
                 double gap=-1.,int fault=0,int skew=0) {
        line.fill(1);tx.fill(0);
        int count=profile==2?5:2;
        int address=profile==2?0x43:0x54;
        if(fault==1)address++;
        double command=(profile==2?360.:744.)+skew;
        int c=int(command);
        if(fault!=2)symbol(command,12.,address);
        if(fault!=3)std::fill(tx.begin()+c-3,tx.begin()+c+124,1);
        if(gap<0.)gap=profile==2?76.8:72.;
        double width=12./rate;
        double start=phase+command+120.+gap;
        if(fault==4)tx.fill(1);
        if(fault==5)count--;
        if(fault==6)symbol(32.,12.,0x55);
        for(int i=0;i<count;i++)
            symbol(start+10.*i*width,width,p[i],(fault==7 && i==0)?0:1);
        if(fault==8)line.fill(1);
        if(fault==9)line.fill(0);
        if(fault==10)std::fill(line.begin()+600,line.begin()+603,0);
    }
    // The independent projection samples are already quantized. Interpolate
    // legal quadrature steps at separate clocks between snapshots. This does
    // not model analog line conditioning or exact disk edge phase.
    void optical(int previous,int next,int t) {
        int delta=int(std::int16_t(next-previous));
        int count=std::abs(delta);
        need(count<29,"unrealistic jump between optical snapshots");
        int lo=0;
        for(int k=0;k<=count;k++) {
            int hi=k==count?period:10+(t-15)*(k+1)/(count+1);
            int q=(previous+(delta<0?-k:k))&3;
            std::fill(gray.begin()+lo,gray.begin()+hi,byte(q^(q>>1)));
            lo=hi;
        }
    }
    template<class T> void drive(T& x,int tick){
        x.level=line[tick];x.outgoing=tx[tick];
        x.qa=gray[tick]>>1;x.qb=gray[tick]&1;
    }
};

template<class T> void step(T& x) {
    x.clk=0;x.eval();
    x.clk=1;x.eval();
}
}
