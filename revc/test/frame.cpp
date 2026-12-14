#include "Vframe_bank.h"
#include <algorithm>
#include <array>
#include <iostream>
#include <stdexcept>
#include <cstdint>
static uint32_t rng=4317;
unsigned next_word() {
    rng^=rng<<13; rng^=rng>>17; rng^=rng<<5; return rng;
}
int main() {
    Vframe_bank d;
    int m[7]={1,2,3,5,5,1,2};
    int direction[21]={},gap[21]={},switches=0,periods=0,denied=0;
    auto step=[&](){
        d.clk=0;d.eval(); d.clk=1;d.eval();
        if(d.upper&d.lower) throw std::logic_error("overlap");
        if(!d.run || d.rst) {
            if(d.upper || d.lower) throw std::logic_error("veto");
            ++denied;
        }
        for(int i=0;i<21;i++) {
            const int v=(d.upper>>i&1)-(d.lower>>i&1);
            if(!v){gap[i]++;continue;}
            if(direction[i]==-v) {
                if(gap[i]<(i>=15?7:2)) throw std::logic_error("short pause");
                ++switches;
            }
            direction[i]=v;
            gap[i]=0;
        }
    };
    d.rst=1;d.run=0;d.a=d.b=d.c=0;
    for(int j=0;j<20;j++) step();
    d.rst=0;d.run=1;
    int accepted=0;
    for(int k=0;k<=900;k++) {
        int word[]={k,900-k,int(next_word()&1023)};
        d.a=word[0];d.b=word[1];d.c=word[2];
        int high[21]={},low[21]={},valleys[7]={};
        // Retire all prior pulses and prime the fractional sequence.
        for(int tick=0;tick<5400;tick++) {
            step();
            if(tick<3600) continue;
            for(int j=0;j<7;j++) valleys[j]+=(d.valley>>j)&1;
            for(int i=0;i<21;i++) {
                high[i]+=(d.upper>>i)&1; low[i]+=(d.lower>>i)&1;
            }
        }
        for(int j=0;j<7;j++) {
            int n=m[j],limit=(72+n-1)/n*n;
            int quiet=j>=5?7:2;
            if(valleys[j]!=n) throw std::logic_error("period error");
            periods+=n;
            for(int a=0;a<3;a++) {
                int x=std::clamp(word[a],limit,900-limit);
                if(j==4) x=(x+n/2)/n*n;
                if(high[3*j+a]!=2*x-n*(1+quiet) || low[3*j+a]!=2*(900-x)+n*(1-quiet)) {
                    std::cerr<<k<<" "<<j<<" "<<a<<" "<<x<<" "<<high[3*j+a]<<" "<<low[3*j+a]<<"\n";
                    throw std::logic_error("pulse integral");
                }
                ++accepted;
            }
        }
    }
    // Asynchronous demands at the digital boundary, including impossible
    // requests. A new run must never defeat the tracked dead interval.
    for(int k=0;k<300000;k++) {
        d.rst=(next_word()%781)==0;
        d.run=(next_word()%53)!=0;
        d.a=next_word()&2047;d.b=next_word()&2047;d.c=next_word()&2047;
        step();
    }
    d.final();
    std::cout<<"{\"widths\":"<<accepted<<",\"periods\":"<<periods
             <<",\"changes\":"<<switches<<",\"inhibited_ticks\":"<<denied<<"}\n";
}
