#include "Vadvance.h"
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>

static void must(bool b,const char* why) {
    if(!b) throw std::logic_error(why);
}
struct Clock {
    Vadvance v;
    int count=0,updates=0;
    void tick(int n=1) {
        for(int k=0;k<n;++k) {
            v.clk=0;v.eval();v.clk=1;v.eval();++count;
        }
    }
    void begin(int dir,uint32_t numerator,int mode) {
        v.rotor=dir>0 ? 4094 : 1;
        v.prepare=0;v.numerator=numerator;v.mode=mode;
        v.reset=1;tick(3);v.reset=0;tick();
        must(!v.ff && !v.lead && !v.busy,"not cleared");
    }
    void move(int n) { v.rotor=(v.rotor+n)&4095;tick(); }
    void check(int voltage,int advance) {
        v.prepare=1;tick();v.prepare=0;
        for(int n=0;n<48;++n) {
            must(v.busy && !v.published,"wrong divider time");tick();
        }
        must(!v.busy && v.published,"missed result");
        if(int16_t(v.ff)!=voltage || int16_t(v.lead)!=advance)
            std::cerr<<count<<" ticks, got "<<int16_t(v.ff)<<" "<<int16_t(v.lead)
                     <<", expected "<<voltage<<" "<<advance<<"\n";
        must(int16_t(v.ff)==voltage && int16_t(v.lead)==advance,"wrong result");
        ++updates;
    }
};
int main() {
    Clock c;
    for(int dir:{1,-1}) for(int n:{63,64,65,121,191,352,555,4096,65538,260000})
        for(int divisor:{1,2333,2900000,4996000,16777215})
        for(int mode:{0,1,2,3,7}) {
            c.begin(dir,divisor,mode);
            c.move(dir); c.check(0,0);
            c.tick(n-50); c.move(dir);
            int raw=n<64?0:dir*std::min(24576,divisor/n);
            int voltage=(mode&1)?raw:0;
            if(mode&4) voltage=(voltage-(voltage<0))/2;
            int lead=(mode&2) && n>=64?dir*227696/n:0;
            c.check(voltage,lead);
            c.move(-dir);c.check(0,0);
        }
    for(int dir:{1,-1}) for(int injection=0;injection<6;++injection) {
        c.begin(dir,4970000,3);
        c.move(dir);c.tick(899);c.move(dir);
        c.check(dir*(4970000/900),dir*(2033*112/900));
        if(injection==0) c.move(2);
        if(injection==1) c.move(-dir);
        if(injection==2) c.tick(3600);
        if(injection==3) c.tick(1050000);
        if(injection>=4) {
            c.v.prepare=1;c.tick();c.v.prepare=0;c.tick(25);
            if(injection==4) c.v.reset=1;
            else c.move(-dir);
            c.tick(24);
            must(!c.v.ff && !c.v.lead && !c.v.busy,"stale correction");
            c.v.reset=0;
        }
        c.check(0,0);
    }
    for(int mode:{11,19}) for(int dir:{1,-1}) {
        c.begin(dir,4970000,mode);
        c.move(dir);
        for(int gap:{800,1200,800,1200,800,1200}) {
            c.tick(gap-1);c.move(dir);
        }
        c.check(dir*4970,dir*227);
        c.tick(1050);c.check(dir*4970,dir*227);
        c.move(-dir);c.check(0,0);
    }
    std::cout<<"{\"ticks\":"<<c.count<<",\"comparisons\":"<<c.updates
             <<",\"faults\":12,\"latency\":48}\n";
}
