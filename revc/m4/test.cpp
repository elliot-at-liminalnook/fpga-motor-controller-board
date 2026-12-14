#include <cmath>
#include <iostream>
#include "execute.hpp"
static void check(bool ok,const char* name) {if(!ok) throw std::logic_error(name);}
int main() {
    Cortex cpu("function.text");
    Settings s{80.f,80.f/2048/12,.4f,.1f,1.f/48,60.f,0.f,0.f,12,1400,0,{}, {}};
    for(int j=0;j<4096;j++)s.sine[j]=std::lround(32767.*std::sin(j*std::acos(-1.)/2048.));
    cpu.setup(s);
    History h{};Result o{};
    Measurements in{1,1,0,31,0,2147483647,0,{}};
    for(auto& line:in.raw) for(auto& reading:line)reading=2048;
    unsigned calls=0,most=0;
    auto step=[&](){
        auto cost=cpu.compare(s,in,h,o);
        most=std::max(most,cost);
        ++calls;
        std::cout<<calls<<" "<<cost<<" "<<o.d<<" "<<o.q<<" "<<o.pulse[0]<<" "
                 <<o.pulse[1]<<" "<<o.pulse[2]<<" "<<o.stop<<"\n";
        ++in.sequence;
    };
    step();
    check(o.pulse[0]==700 && o.pulse[1]==700 && o.pulse[2]==700 && !o.stop,"zero input");
    in.request_uA=10000000;
    step();
    check(o.pulse[0]==700 && o.pulse[1]==826 && o.pulse[2]==574,"q step");
    in.request_uA=0;
    for(auto& line:in.raw) {
        line[0]=line[3]=2176;
        line[1]=line[2]=line[4]=1984;
    }
    h={};in.sequence=1;
    step();
    check(o.d==5.f && o.q==0.f && o.pulse[0]==645 && o.pulse[1]==755 &&
          o.pulse[2]==755,"d step");
    in.angle=16384;
    step();
    check(o.d==0.f && o.q== -5.f,"rotation");
    --in.sequence;
    step();
    check(o.stop==1u && !o.pulse[1],"sequence");
    step();check(o.stop==1u && !o.pulse[2],"no restart");
    h={};in.sequence=1;
    in.raw[11][3]=4095;
    step();check(o.stop&2u,"rail");
    h={};in.sequence=1;
    for(auto& line:in.raw)line[3]=2048;
    step();check(o.stop&4u,"mismatch");
    step();step();check(o.stop==4u,"initial fault cause");
    h={};in.sequence=1;
    for(auto& line:in.raw)line[3]=2144;
    step();check(!o.stop,"marginal sample");
    step();check(o.stop&8u,"persistent sample");
    h={};in.sequence=1;
    s.n=21;cpu.setup(s);
    step();check(o.stop==1u,"excess window");
    h={};in.sequence=1;
    for(auto& line:in.raw)for(auto& value:line)value=2048;
    s.n=12;s.timer=1;cpu.setup(s);
    step();check(o.stop==32u,"sentinel rejected");
    h={};in.sequence=1;
    in.timed_span=-13440;in.age=6734;
    step();check(o.stop==0,"edge timeout equality");
    in.age=6735;
    step();check(o.stop==32u,"late edge");
    h={};in.sequence=1;in.timed_span=0;in.age=0;
    s.zero[0]=12.f;cpu.setup(s);
    for(auto& line:in.raw)line[0]=2049;
    step();check(!o.stop && o.q==0 && o.d==0,"subtract one count");
    s.zero[4]=48.125f;cpu.setup(s);
    step();check(o.stop&64u,"invalid stored calibration");
    std::cout<<"Checked "<<calls<<" calls max "<<most<<" instructions\n";
}
