// Independent drive generator. Times are in drive clocks before conversion
// to the asynchronous monitoring grid. Both physical command lines change.
#include "Vrepeat_guard.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <string>

static void check(bool x,const char* what) {
    if(!x)throw std::runtime_error(what);
}
static unsigned counter=0,span=7;
static void tick(Vrepeat_guard& u) {
    counter+=span;
    u.forwarded=unsigned((counter>>5)&1);
    u.monitor_clk=0;u.eval();
    u.monitor_clk=1;u.eval();
}
static void setup(Vrepeat_guard& u) {
    u.reset_n=0;u.hard_ok=0;
    counter=0;span=7;
    u.low=0;u.high=0;u.proof_valid=1;u.marker=u.arm=0;
    for(int i=0;i<5;i++)tick(u);
    u.reset_n=u.hard_ok=1;
    for(int i=0;i<120;i++)tick(u);
    check(!u.allow && !u.reason && u.qualified,"unexpected grant");
    u.arm=1;tick(u);u.arm=0;
}
struct Event {
    int when,mask;
    bool enter;
    bool operator<(const Event& b) const {return when<b.when;}
};
struct Sample {
    int trip,reason,after,origin;
};
static Sample trial(Vrepeat_guard& u,unsigned seed,int offset,int phase,int cycle,
                    int amount,const std::string& defect) {
    setup(u);
    const int corner=int(seed%3)-1;
    double mhz=96.*(1.+corner*.0001);
    double ratio=mhz/(168.*(1.-corner*.0001));
    double start=128.+((seed/3)%23)/23.;
    auto count=[&](double drive,double error) {
        return int(std::floor(start+drive*ratio+error*.001*mhz));
    };
    std::vector<Event> events;
    int epoch=0,origin=0,finish=0,first=0;
    for(int k=0;k<4;k++) {
        int motion=(int((seed/69+k)%3)-1)*4;
        int strobe=count(epoch,(k%2?-1.:1.)*100.*(seed%2?1.:-1.));
        if(k==1)origin=strobe;
        if(k==2 && defect=="marker")first=strobe;
        if(k==3)finish=strobe+10;
        if(!(k==2 && defect=="marker")) {
            events.push_back({strobe,64,true});
            events.push_back({strobe+35,64,false});
        }
        if(k==3)break;
        for(int j=0;j<3;j++)for(int line=0;line<3;line++) {
            int a=epoch+j*2800;
            int b=a+2800+(j==2?motion:0);
            double delay=line==phase?double(offset)/16.:
                112.+((seed+997*line+823*k)%18817)/16.;
            bool hit=k==1 && line==phase && (j==cycle || defect=="all");
            if(hit && defect=="omit") {first=count(a+delay,-6.);continue;}
            int s=(int(seed/2)+line+j+k)%2?1:-1;
            int alt=(seed/4)%2?1:-1;
            double front=delay,back=delay,dead=10;
            if(hit) {
                if(defect=="duty" || defect=="all") {front+=amount;back+=amount;}
                if(defect=="held")back=-18.;
                if(defect=="slide") {front+=amount;back-=amount;}
                if(defect=="tail")back+=amount;
                if(defect=="blank")dead=amount;
                if(!first && defect!="marker") {
                    double begin=a+std::min(delay,front);
                    if(defect=="tail" || defect=="held")begin=b-std::max(delay,back);
                    if(defect=="blank")begin+=std::min(dead,10.);
                    first=count(begin,-6.);
                }
            }
            int input=1<<line;
            events.push_back({count(a+front,6.*s*alt),input<<3,false});
            events.push_back({count(a+front+dead,6.*s),input,true});
            events.push_back({count(b-back,-6.*s),input,false});
            events.push_back({count(b-back+10,-6.*s*alt),input<<3,true});
        }
        epoch+=8400+motion;
    }
    std::sort(events.begin(),events.end());
    unsigned next=0,word=56;
    bool live=false;
    int stop=-1,why=0;
    for(int j=0;j<=finish;j++) {
        while(next<events.size() && events[next].when==j) {
            auto e=events[next++];
            if(e.enter)word|=e.mask;else word&=~e.mask;
        }
        u.high=word&7;u.low=(word>>3)&7;u.marker=word>>6;
        tick(u);
        if(j==180)check(u.allow,"missing healthy grant");
        if(u.allow) {
            check(stop<0,"grant returned");
            live=true;
        } else if(live && stop<0) {
            stop=j;
            why=int(u.reason);
        }
    }
    if(stop>=0)check(stop>=origin-1 && why,"trip before fault");
    return {stop,why,stop<0?0:stop-(first?first:origin),origin};
}
static void reset_trial(Vrepeat_guard& u) {
    setup(u);
    u.marker=1;u.low=7;for(int i=0;i<5;i++)tick(u);
    check(u.allow,"initial activation");
    // A pulse entirely between rising edges must withdraw permission.
    u.arm=1;u.hard_ok=0;u.eval();
    check(!u.allow,"missed external veto");
    u.hard_ok=1;u.eval();
    check(!u.allow,"unsafe release");
    u.marker=0;
    for(int i=0;i<20;i++)tick(u);
    u.marker=1;for(int i=0;i<10;i++)tick(u);
    check(!u.allow,"held arm bypassed restart");
    setup(u);
    u.marker=1;for(int i=0;i<5;i++)tick(u);
    u.proof_valid=0;tick(u);
    check(!u.allow && u.reason,"lost qualification");
    for(unsigned mode:{0u,3u,16u}) {
      unsigned worst=0,minimum=96;
      for(unsigned pos=0;pos<32;pos++) {
        setup(u);
        u.marker=1;u.low=7;
        for(unsigned i=0;i<14+pos;i++)tick(u);
        check(u.allow,"pre-fault qualification");
        span=mode;
        unsigned late=0;
        do {tick(u);++late;}while(u.allow && late<96);
        worst=std::max(worst,late);
        minimum=std::min(minimum,late);
        check(!u.allow && (u.reason&4) && (mode!=0 || late<=10),"clock fault");
        span=7;
        for(int i=0;i<100;i++)tick(u);
        check(!u.allow && u.reason,"clock recovery rearmed motor");
      }
      std::cout<<"clock 0 "<<mode<<" 32 32 "<<minimum<<" "<<worst<<" 0 0 32\n";
    }
}
int main() {
    Vrepeat_guard u;
    std::cout<<"fault cycle offset runs tripped min_ticks max_ticks pairs edges timing\n";
    reset_trial(u);
    auto many=[&](std::string defect,int cycle,int amount,int n) {
        int caught=0,lo=100000,hi=-1,pair=0,spacing=0,time=0;
        for(int j=0;j<n;j++) {
            int offset=(j%9==0?1792:j%9==1?20608:1792+(j*937)%18817);
            int line=(j/3)%3;
            auto r=trial(u,j,offset,line,cycle,amount,defect);
            if(r.trip<0)continue;
            ++caught;lo=std::min(lo,r.after);hi=std::max(hi,r.after);
            if(r.reason&2)++pair;
            if(r.reason&1)++spacing;
            if(r.reason&4)++time;
        }
        std::cout<<defect<<" "<<cycle<<" "<<amount<<" "<<n<<" "<<caught<<" "
            <<(caught?lo:-1)<<" "<<hi<<" "<<pair<<" "<<spacing<<" "<<time<<std::endl;
    };
    many("healthy",0,0,1242);
    for(int k=0;k<3;k++) {
        for(int z:{-8,-4,-1,1,4,8})many("duty",k,z,207);
        many("tail",k,8,207);
        many("omit",k,0,207);
        many("held",k,0,207);
        many("blank",k,0,207);
        many("blank",k,22,207);
        many("slide",k,-8,207);
    }
    many("marker",0,0,207);
    many("all",0,8,207);
}
