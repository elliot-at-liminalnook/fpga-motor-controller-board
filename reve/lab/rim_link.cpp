#include "Ve_wheel.h"
#include "../controller/rim.h"
#include <array>
#include <stdexcept>
#include <iostream>
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <vector>
#include <fstream>

namespace {
void need(bool x,const char* what){if(!x)throw std::runtime_error(what);}
unsigned crc(unsigned v,unsigned b){
    v^=b&255;
    for(int i=0;i<8;++i)v=(v<<1)^((v&128)?7:0);
    return v&255;
}
std::array<unsigned,12> monitor(unsigned j,bool copy){
    std::array<unsigned,12> packet={j>>8,j&255,0,0,17,148,248,248,245,116,160,0};
    if(copy){packet[8]=12;packet[9]=31;packet[10]=80;}
    unsigned v=copy?165:90;
    for(int i=0;i<11;i++)v=crc(v,packet[i]);
    packet[11]=v;
    return packet;
}
std::uint64_t message(unsigned frame,unsigned n){
    unsigned body=(frame<<16)|(n<<4)|12;
    unsigned v=195;
    for(int k=24;k>=0;k-=8)v=crc(v,body>>k);
    return (std::uint64_t(body)<<8)|v;
}
int bit(const std::array<unsigned,12>& p,int k){return (p[k/8]>>(7-k%8))&1;}
struct Stim {
    unsigned count,beams;
};

void replay(Ve_wheel& dut,const std::string& key,int test,int flip,const std::vector<Stim>& readings){
    dut.reset=1;dut.hard_ok=0;
    for(int i=0;i<4;i++){dut.clk=0;dut.eval();dut.clk=1;dut.eval();}
    dut.reset=0;dut.hard_ok=1;dut.consent=1;dut.offer=1;
    ERim observer{};
    unsigned first=0;
    int issue=-1,failed=-1,start=-1,stop=-1,count=0,alarm=-1;
    constexpr int at=45;
    auto word=readings[0];
    std::uint64_t report=0;
    unsigned last=0;
    for(int j=0;j<3*int(readings.size());j++) {
        int idx=j/3;
        if(j%3==0){
            word=readings[idx];
            if(test==1 && idx>=at)word.count=last;
            if(test==2 && idx>=at)word.beams=(idx&1)?3:0;
            if(test==3 && idx==at)word.count=3333;
            if(test==4 && idx==at)word.count=(last+3)%3200;
            ERimRead z{unsigned(idx),1,word.count,word.beams};
            if(er_test(&observer,&z) && issue<0){first=observer.error;issue=j;}
            last=word.count;
            report=message(idx,word.count);
            if(test==5 && idx==at)report=message(idx-1,word.count);
            if(test==6 && idx==at)report^=(std::uint64_t(1)<<flip);
            if(test==7 && idx==at)report=0;
        }
        auto m=monitor(j&65535,false),a=monitor(j&65535,true);
        if(test==8 && idx==at)m[1]^=2;
        dut.proof=j>7;dut.idle=0;
        dut.beam_a=(word.beams>>1)&1;dut.beam_b=word.beams&1;
        for(int k=0;k<400;k++){
            dut.clk=0;
            dut.marker=k>=8 && k<11;
            dut.identity=k==9;
            dut.test_start=j==7 && k==5;
            dut.renew=(j%60==0 || j==8) && k==32;
            dut.ack=j==60 && k>=250;
            dut.rx=(j+k)%5==0;
            dut.hard_ok=!(test==9 && j==3*at && k==33);
            if(k>=120 && k<312){
                int ib=(k-120)/2;
                dut.driving=bit(m,ib);
                dut.watching=bit(a,ib);
                dut.shaft=ib<40?((report>>(39-ib))&1):(ib&1);
            }else{dut.driving=0;dut.watching=0;dut.shaft=k&1;}
            dut.eval();
            if(!dut.hard_ok)need(!dut.permit,"external veto not immediate");
            need(dut.ss_n==(k<120 || k>=313),"select changed");
            need(dut.sclk==(k>=120 && k<312 && (k&1)),"bus clock mismatch");
            dut.clk=1;dut.eval();
            if(dut.ring_lost && failed<0)failed=400*j+k;
            if(dut.reason && alarm<0)alarm=400*j+k;
            if(dut.permit){
                need(dut.ring_ready && !dut.reset && dut.hard_ok && stop<0,"unqualified restart");
                if(start<0)start=400*j+k;
                count++;
            }else if(start>=0 && stop<0)stop=400*j+k;
        }
    }
    if(test>=5 && test<=7)issue=3*at;
    if(issue>=0){
        need(failed>=issue*400+200 && failed<=issue*400+202,"observer mismatch");
        need(stop<0 || stop==failed+1,"withdrawal latency");
        need(alarm==failed,"alarm missing");
    }else need(failed<0,"false motion trip");
    if(test>=8)need(stop>=0 && stop<=3*at*400+325,"legacy veto lost");
    else if(issue<0)need(stop<0,"unexpected stop");
    if(issue<0 || issue>62)need(start==60*400+399,"manual arm mismatch");
    else need(start<0,"armed after early capture error");
    std::cout<<key<<","<<test<<","<<flip<<","<<readings.size()<<","<<issue<<","<<first<<","
             <<failed<<","<<alarm<<","<<start<<","<<stop<<","<<count<<"\n";
}

std::vector<Stim> turn(int size) {
    std::vector<Stim> r;
    for(int k=0;k<size;k++){
        double units=.999+.026*std::sin(k*.003)+.0001*std::sin(k*.019);
        unsigned n=unsigned(std::llround(3200.*units))%3200;
        unsigned q=unsigned(std::floor(units*384.+.3))&3;
        r.push_back({n,q^(q>>1)});
    }
    return r;
}
} // namespace
int main(int argc,char **argv){
    Ve_wheel dut;
    std::cout<<"case,defect,bit,observations,C_period,C_cause,port_tick,signaled_tick,first_permission,last_edge,enabled_ticks\n";
    replay(dut,"rollover",0,-1,turn(65540));
    for(int j=1;j<=9;j++)
        for(int k=0;k<(j==6?40:1);k++)
            replay(dut,"fault",j,k,turn(160));
    for(int i=1;i<argc;i++){
        std::ifstream data(argv[i],std::ios::binary);
        std::vector<Stim> stream;
        unsigned char record[3];
        while(data.read(reinterpret_cast<char*>(record),3))
            stream.push_back({unsigned(record[1])*256+record[0],record[2]});
        need(data.eof() && data.gcount()==0 && stream.size()>100,"lost trace");
        replay(dut,"trial_"+std::to_string(i),0,-1,stream);
    }
    dut.final();
}
