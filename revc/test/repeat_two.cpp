// Replay registered commands from two Arm runs. No ability to drive a pin.
#include "Vrepeat_two.h"
#include <iostream>
#include <fstream>
#include <vector>
#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <array>
struct Event {
    int at,mask;
    bool set;
    bool operator<(const Event& e)const{return at<e.at;}
};
struct Frame {int a,b,c,trim;};
using Series=std::vector<Frame>;
static void check(bool ok,const char* why) {
    if(!ok)throw std::runtime_error(why);
}
static void step(Vrepeat_two& u) {
    u.monitor_clk=0;u.eval();u.monitor_clk=1;u.eval();
}
static int populate(std::vector<Event>& ev,const Series& frames,int drive,int mode,int fault) {
    int offset=drive*21;
    double clock=96.*(1.+.0001*mode);
    double rate=clock/(168.*(1.-.0001*mode));
    auto when=[&](double at,double dt) {
        return int(std::floor(offset+147.+rate*at+dt*.001*clock));
    };
    int base=0,origin=0;
    Frame issued{11200,11200,11200,0};
    for(int k=0;k<=int(frames.size());k++) {
        int sign=((k+drive)%2?-1:1);
        int mark=when(base,sign*100.);
        ev.push_back({mark,1<<(drive+12),true});
        ev.push_back({mark+40,1<<(drive+12),false});
        if(k==int(frames.size()))break;
        int change=frames[k].trim;
        int delays[]={issued.a,issued.b,issued.c};
        for(int j=0;j<3;j++)for(int n=0;n<3;n++) {
            int front=base+2800*j;
            int back=front+2800+(j==2?change:0);
            double t=delays[n]/16.;
            if(k==240 && j==2 && n==1 && drive==fault) {
                double moved=t+(t>700.?-8.:8.);
                origin=when(front+std::min(moved,t),-6);
                t=moved;
            }
            int h=1<<(n+3*drive),l=h<<6;
            double skew=sign*6.*((j+n)%2?1.:-1.);
            ev.push_back({when(front+t,skew),l,false});
            ev.push_back({when(front+t+10.,-skew),h,true});
            ev.push_back({when(back-t,-skew),h,false});
            ev.push_back({when(back-t+10.,skew),l,true});
        }
        base+=8400+change;
        issued=frames[k];
    }
    return origin;
}
int main(int argc,char** argv) {
    check(argc==2,"replay file");
    std::ifstream in(argv[1]);
    std::array<Series,2> data;
    for(auto& track:data)for(int j=0;j<840;j++) {
        Frame d;
        check(bool(in>>d.a>>d.b>>d.c>>d.trim),"incomplete frame");
        track.push_back(d);
    }
    std::string extra;
    check(!(in>>extra),"trailing frame");
    Vrepeat_two u;
    std::cout<<"rate fault first second origin delay cycles\n";
    for(int mode=-1;mode<=1;mode++)for(int fault=-1;fault<=1;fault++) {
        std::vector<Event> events;
        int origin=0;
        for(int i=0;i<2;i++)origin+=populate(events,data[i],i,mode,fault);
        std::sort(events.begin(),events.end());
        u.reset_n=0;u.hard_ok=3;u.proof_valid=3;
        u.marker=u.forwarded=u.arm=u.low=u.high=0;
        for(int j=0;j<6;j++)step(u);
        u.reset_n=1;
        unsigned index=0,word=0;
        int disabled[]={-1,-1};
        for(int j=0;j<=events.back().at;j++) {
            if(j==116)word=63<<6;
            while(index<events.size() && events[index].at==j) {
                auto& e=events[index++];
                if(e.set)word|=e.mask;else word&=~unsigned(e.mask);
            }
            u.arm=j==110?3:0;
            u.forwarded=(((j*7)>>5)&1)|((((j*7+11)>>5)&1)<<1);
            u.marker=word>>12;u.high=word&63;u.low=(word>>6)&63;
            step(u);
            if(j==190)check(u.allow==3,"activation");
            if(j>190)for(int n=0;n<2;n++) {
                if(u.allow&(1<<n))check(disabled[n]<0,"rearm");
                else if(disabled[n]<0)disabled[n]=j;
            }
        }
        for(int n=0;n<2;n++)
            check(n==fault ? disabled[n]>=origin && disabled[n]-origin<=16 :
                              disabled[n]<0,"unexpected shutdown or missed pulse");
        std::cout<<mode<<" "<<fault<<" "<<disabled[0]<<" "<<disabled[1]<<" "<<origin<<" "
                 <<(fault<0?-1:disabled[fault]-origin)<<" "<<events.back().at+1<<std::endl;
    }
}
