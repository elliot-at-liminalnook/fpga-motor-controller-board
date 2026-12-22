// Run the independent listener against every serial bit, not a decoded value.
#include "Ve_travel.h"
#include "tap_pins.hpp"
#include <fstream>
#include <iomanip>

namespace ep {
struct Test {
    Ve_travel rtl;
    Pins pins;
    int first=-1;
    unsigned clocks=0;
    void reset(unsigned kind,int origin=0){
        rtl.reset=1;rtl.reader=kind;rtl.outgoing=0;rtl.level=1;
        int gray=(origin&3)^((origin&3)>>1);
        rtl.qa=gray>>1;rtl.qb=gray&1;
        for(int i=0;i<4;i++)step(rtl);
        rtl.reset=0;first=-1;clocks=0;
        need(!rtl.veto,"reset did not clear latch");
    }
    int run(int expected=-1,int disc=-1){
        for(int i=0;i<period;i++) {
            pins.drive(rtl,i);
            if(i==period-1 && !rtl.veto){
                if(expected>=0)need(rtl.acquired==expected,"packet mismatch");
                if(disc>=0 && rtl.actual!=disc){
                    std::cerr<<"counter "<<rtl.actual<<"/"<<disc<<" at "<<clocks<<"\n";
                    need(false,"disc mismatch");
                }
            }
            step(rtl);
            if(rtl.veto && first<0)first=int(clocks);
            if(first>=0)need(rtl.veto,"veto cleared while running");
            clocks++;
        }
        need(rtl.phase==0,"slip in time base");
        return rtl.cause;
    }
    void diagnostics(){
        std::cout<<"reader,category,change,rate,phase,gap_ticks,status,first\n";
        for(unsigned k=0;k<3;k++) {
            double gap=k==2?76.8:72.;
            unsigned width=k==2?40:16;
            int value=k==2?1413:5652;
            for(int f=1;f<=12;f++){
                reset(k);
                pins.optical(0,0,200);
                pins.prepare(k,seal(k,value),.15,1.,gap,f);
                if(f==11)std::fill(pins.gray.begin()+900,pins.gray.end(),3);
                if(f==12)rtl.reader=(k+1)%3;
                int result=run();
                std::cout<<k<<",fault,"<<f<<",1,0.15,"<<gap<<","<<result<<","<<first<<"\n";
                if(f!=10)need(result,"uncaught injection");
            }
            for(unsigned a=0;a<width;a++)for(unsigned b=a;b<width;b++){
                reset(k);
                auto reply=seal(k,value);
                reply[a/8]^=1u<<(a%8);
                if(a!=b)reply[b/8]^=1u<<(b%8);
                pins.optical(0,0,200);
                pins.prepare(k,reply,.25);
                int result=run();
                std::cout<<k<<(a==b?",single,":",double,")<<a*64+b
                         <<",1,0.25,"<<gap<<","<<result<<","<<first<<"\n";
                if(a==b)need(result,"single bit error");
            }
            for(double freq:{.94,.96,.98,.99,1.,1.01,1.02,1.04,1.06})
                for(double delta:{-24.,-8.,0.,8.,16.,24.,48.})
                  for(int phase=0;phase<8;phase++){
                    reset(k,phase);
                    pins.optical(phase,phase,200);
                    int outcome=0;
                    for(int x:{0,419,803,2371}){
                        int v=k==2?x:4*x;
                        pins.prepare(k,seal(k,v),phase*.125,freq,gap+delta);
                        outcome=run();
                    }
                    std::cout<<k<<",timing,0,"<<freq<<","<<phase*.125<<","<<gap+delta
                             <<","<<outcome<<","<<first<<"\n";
                    if(std::abs(freq-1.)<.020001 && !delta)need(!outcome,"nominal clock range");
                  }
            for(int scenario=0;scenario<8;scenario++){
                reset(k);
                int result=0;
                for(int j=0;j<24;j++) {
                    int raw=(scenario==1 || scenario==2)?(j%(scenario+1))*4:0;
                    int step=scenario==0?0:scenario==3?-1:scenario==4?2:1;
                    int d=step*j;
                    int old=j?step*(j-1):0;
                    if(scenario==5){old=std::min(old,4);d=std::min(d,4);}
                    if(scenario==6){old=std::min(old,5);d=std::min(d,5);}
                    if(scenario==7){old=std::abs(old-2)%4;d=std::abs(d-2)%4;}
                    pins.optical(old,d,200);
                    pins.prepare(k,seal(k,raw));
                    result=run();
                }
                std::cout<<k<<",travel,"<<scenario<<",1,0,"<<gap<<","<<result<<","<<first<<"\n";
            }
        }
    }

    void bench(const char* name){
        std::ifstream stream(name,std::ios::binary);
        need(bool(stream),"missing input");
        auto get=[&](){
            int x=stream.get();need(x>=0,"short fixture");return x;
        };
        auto big=[&](){
            int x=get();return x*256+get();
        };
        std::cout<<"id,frames,first,status\n";
        int id=0;
        while(stream.peek()!=EOF){
            int k=get(),n=big();
            need(k<3 && n>0,"unknown case");
            int origin=0,prev=0,delayed=0;
            for(int j=0;j<n;j++){
                int count=big();
                Reply reply{};
                for(auto& x:reply)x=byte(get());
                int angle=reply[0]+(reply[1]<<8);
                if(!j){
                    reset(k,count);
                    origin=prev=count;
                }
                pins.optical(prev,count,k==0?200:k==1?600:1000);
                pins.prepare(k,reply,.125*((j+id)%8),1.+.01*((id%5)-2));
                int disc=int(std::uint16_t(count-origin));
                run(angle&16383,k==0?disc:delayed);
                prev=count;delayed=disc;
            }
            std::cout<<id++<<","<<n<<","<<first<<","<<int(rtl.cause)<<"\n";
        }
    }
};
}
int main(int argc,char** argv) {
    try {
        ep::Test t;
        if(argc==1)t.diagnostics();
        else t.bench(argv[1]);
    } catch(const std::exception &e){
        std::cerr<<e.what()<<"\n";
        return 1;
    }
    return 0;
}
