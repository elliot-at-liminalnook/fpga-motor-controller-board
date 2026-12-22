#pragma once
#include "../controller/coasting.h"
namespace spill {
struct Spec {
    int policy,knee,width,orientation,bias,delay,bad,at;
};
static thread_local Spec common{};
struct Return {
    EBrakeLog log{};
    double last=0.,data[32]{};
    int measured=0;
    double speed=0.;
    bool next(int k,double actual,double target,double &applied) {
        auto g=common;
        if(!g.policy){applied=target;return true;}
        auto now=std::uint64_t(k+20)*50;
        data[k&31]=actual;
        int lag=g.delay;
        int offset=g.bias;
        if(g.bad==3)lag+=clocked_index();
        if(g.bad==4)offset+=100*(clocked_index()-1);
        auto seen=k>=lag?data[(k-lag)&31]:42.;
        measured=int(std::round((seen*1000.+offset)/20.))*20;
        bool present=g.at<0||k<g.at;
        if(!present && g.bad==1)measured=42000;
        if(!present && g.bad==2)measured=48000;
        if(!present && g.bad==5 && !clocked_index())measured=42000;
        if(!present && g.bad==6)speed=-speed;
        EBrakePlan plan{unsigned(g.knee),unsigned(g.width),unsigned(g.policy),g.orientation};
        EBrakeInput request{unsigned(k+1),1,1,1,now,now+50,now-50,49999,
                    int(std::round(1000.*target)),unsigned(measured),int(std::round(speed))};
        if(!present && g.bad==7)request.observed_us-=50;
        if(!present && g.bad==8)request.live=0;
        if(!present && g.bad==9)request.coast=0;
        int value=0;
        auto ok=eb_reduce(&log,&plan,&request,&value);
        applied=value*.001;
        last=log.loss;
        return ok;
    }
    static int clocked_index(){return assembly::clocked->active;}
};
}
extern "C" int e_choose_spill(const int *words,int count) {
    if(!words || count*sizeof(int)!=sizeof(spill::Spec))return -1;
    std::memcpy(&spill::common,words,sizeof(spill::Spec));
    auto &q=spill::common;
    if(q.policy<0||q.policy>3||q.delay<0||q.delay>24||
       q.bias< -5000||q.bias>5000||q.bad<0||q.bad>9)return -2;
    return 0;
}
