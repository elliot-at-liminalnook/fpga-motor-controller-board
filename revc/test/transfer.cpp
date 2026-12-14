#include "../plant/transfer.hpp"
#include <iostream>
#include <string>

using namespace support;
static void assert_eq(bool ok,const char* message) {
    if(!ok) throw std::logic_error(message);
}
int main() {
    static constexpr int ms=36000;
    int injected=0,conditions=0;
    for(int fail=-1;fail<=19;fail++) {
        Control ctrl;
        const int end=88*ms;
        Sample seat{},link{};
        for(int t=0;t<=end;t+=1800) {
            // Transfer from 17.28 N m at the support to 17.28 on the
            // transducer. Arbitrarily short transfer cannot skip the dwell.
            bool loaded=t>=5*ms;
            seat={loaded?0.:17.28,t,false};
            link={loaded?17.28:0.,t,false};
            bool arm=true,good=true,motion=false,supported=true;
            if(t>=55*ms) {
                switch(fail) {
                  case 0: arm=false;break;
                  case 1: good=false;break;
                  case 2: seat.overflow=true;break;
                  case 3: link.overflow=true;break;
                  case 4: seat.arrived=t-7501;break;
                  case 5: link.arrived=-1;break;
                  case 6: motion=true;break;
                  case 7: supported=false;break;
                  case 8: seat.Nm=-2.;break;
                  case 9: link.Nm=0.;break;
                  case 10: seat.Nm=.65;link.Nm=17.88;break;
                  case 11: if(t>=59*ms+ms/2) link.Nm=10.;break;
                  case 12: seat.arrived=t+1;break;
                  case 13: if(t==58*ms) arm=false;break;
                  case 14: --seat.arrived;break;
                  case 15: link.Nm=std::nan("");break;
                  case 16: if(t==55*ms) continue;break;
                  case 17: if(t==55*ms) ctrl.inspect(t,arm,good,supported,motion,seat,link);break;
                  case 18: if(t==55*ms) ctrl.update(t,seat,link);break;
                }
            }
            ctrl.inspect(t,arm,good,supported,motion,seat,link);
            if(t%(ms/2)==0 && !(fail==19 && t==55*ms)) ctrl.update(t,seat,link);
            if(ctrl.ready) {
                assert_eq(ctrl.healthy>=11 && ctrl.asked>=59*ms,"early release");
                assert_eq(arm && good && supported && !motion,"veto ignored");
                assert_eq(seat.fresh(t) && link.fresh(t),"missing data");
            }
            if(ctrl.abort>=0) assert_eq(!ctrl.ready && ctrl.latch,"automatic restart");
            ++conditions;
        }
        if(fail<0) assert_eq(ctrl.ready && ctrl.asked==59*ms,"good transfer");
        else {
            ++injected;
            assert_eq(!ctrl.ready && ctrl.latch,"bad transfer");
            if(fail!=11) assert_eq(ctrl.asked<0,"permission granted");
        }
    }
    int restarts=0;
    for(int i=0;i<8;++i) {
        Control c;c.opened=1;c.stop(7,i==7?1:2);
        assert_eq(c.carrying(7,true,true,true,true,5,10)==(i!=7),"eligibility");
        int tick=i==4 ? 17 : 12;
        assert_eq(!c.carrying(tick,i!=0,i!=1,i!=2,i==3,i==5?-1:5,i==6?4:10),"missed veto");
        assert_eq(!c.carrying(tick+1,true,true,true,false,5,20),"restored carry");
        restarts++;
    }
    std::cout<<"{\"conditions\":"<<conditions<<",\"rejected\":"<<injected<<",\"blocked_restarts\":"<<restarts<<"}\n";
}
