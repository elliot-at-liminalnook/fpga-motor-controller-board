#include "Vperiod_current.h"
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#define REQUIRE(e) do{ if(!(e)){std::cerr<<__LINE__<<" "<<#e<<"\n";std::exit(1);} }while(0)

// Direct finite convolution of raw 0/1 values. No rolling sums.
std::array<int,964> weight{};
int comparisons=0,polarity=0,events=0;
struct Stream {
    Vperiod_current v;
    std::vector<int> history;
    uint32_t state=2395;
    int expected=0,when=-100;
    bool check=false;
    Stream(){reset();}
    void tick(int stream,int mark,int capture) {
        v.stream=stream;v.mark=mark;v.capture=capture;
        v.clk=0;v.eval();v.clk=1;v.eval();
    }
    void reset(){
        v.reset=1;tick(1,1,1);
        REQUIRE(!v.ready && !v.cadence && !v.rail && v.current==0);
        v.reset=0;history.clear();when=-100;
    }
    void bit(int b,int change=0) {
        int n=history.size();
        bool mark=(n%900)==899;
        if(change==1) mark=true;
        if(change==2) mark=false;
        tick(b,mark,true);
        history.push_back(b);
        if(n>=10800 && mark && check) {
            int sum=0;
            for(int i=2;i<964;++i) sum+=weight[i]*history[n-i];
            REQUIRE(int(v.result)==sum);
            // Convert directly from density. Round in physical units.
            double amps=256.*(.5-double(sum)/(32.*32.*900.));
            int raw=int(std::lround(amps*32768./80.));
            expected=std::clamp(raw,-32767,32767);
            when=n;
        }
        tick(b,change==3,false);
        if(n==when+8 && check) {
            if (int16_t(v.current)!=expected) std::cerr<<n<<" got "<<int16_t(v.current)
                <<" expected "<<expected<<" valid "<<int(v.ready)<<" excess "<<int(v.excess)
                <<" sum "<<v.result<<" at "<<when<<"\n";
            REQUIRE(int16_t(v.current)==expected);
            ++comparisons;
        }
    }
    void random(int count) {
        for(int k=0;k<count;k++){
            state=1664525*state+1013904223;
            bit(state>>31);
        }
    }
    void periodic(int ones,int size,int count) {
        for(int k=0;k<count;k++)
            bit(((k+1)*ones)/size-(k*ones)/size);
    }
};
int main(){
    for(int i=0;i<900;i++) for(int j=0;j<32;j++) for(int k=0;k<32;k++)
        ++weight[2+i+j+k];
    Stream m;
    m.check=true;
    m.random(900*312+32);
    REQUIRE(m.v.ready && !m.v.rail && !m.v.cadence);
    m.check=false;
    for(int ones:{4,19,23,49,64,79,105,109,124}) {
        Stream c;
        c.check=true;
        c.periodic(ones,128,900*18+36);
        REQUIRE(!c.v.cadence && !c.v.rail);
        int amps=(64-ones)*2;
        REQUIRE(int16_t(c.v.current)==std::clamp(int(std::lround(amps*409.6)),-32767,32767));
        REQUIRE(bool(c.v.ready)==(std::abs(amps)<80));
        ++polarity;
    }
    for(int corrupt:{0,1,2,3,4}){
        Stream c;
        c.periodic(1,2,900*17);
        REQUIRE(c.v.ready);
        if(corrupt<2) {
            for(int i=0;i<96;i++) c.bit(corrupt);
            REQUIRE(c.v.rail);
        } else {
            if(corrupt==2)c.bit(0,1);
            if(corrupt==3) {
                c.periodic(1,2,899);
                c.bit(1,2);
            }
            if(corrupt==4)c.bit(0,3);
            REQUIRE(c.v.cadence);
        }
        REQUIRE(!c.v.ready);
        c.periodic(1,2,2700);
        REQUIRE(!c.v.ready);
        c.reset();
        c.periodic(1,2,900*17);
        REQUIRE(c.v.ready);
        ++events;
    }
    // A brief fast-path excess need not foul the whole average. The
    // current word cannot regain validity until a clean full window.
    for(int n:{4,124}) {
        Stream c;
        c.periodic(1,2,900*17);
        REQUIRE(c.v.ready);
        c.periodic(n,128,396);
        REQUIRE(!c.v.ready && c.v.excess && !c.v.rail);
        c.periodic(1,2,900-396);
        REQUIRE(!c.v.ready && !c.v.excess);
        c.periodic(1,2,900);
        REQUIRE(!c.v.ready);
        c.periodic(1,2,9);
        REQUIRE(c.v.ready && !c.v.cadence);
        ++events;
    }
    std::cout<<"{\"independent_sums\":"<<comparisons<<",\"densities\":"<<polarity
        <<",\"failed_streams\":"<<events<<"}\n";
}
