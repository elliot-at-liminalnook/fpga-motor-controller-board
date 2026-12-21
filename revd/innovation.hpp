// Moving wrist. A measured acceleration history predicts a force change.
// This numerical study supplies no trigger time, mass or hidden contact state.
#pragma once
#include <algorithm>
#include <cmath>
namespace innovation {
constexpr int taps=32;
struct Model {double mode,w[2*taps];};
thread_local Model model{};
struct Response {
    double level=0.,history[taps]{};
    double clean(int frame,double reading,double acceleration) {
        if(frame<38000 || model.mode==0.)return reading;
        if(frame==38000)level=std::clamp(reading,.4,4.);
        for(int j=taps-1;j>0;--j)history[j]=history[j-1];
        history[0]=acceleration;
        double drift=0.;
        if(model.mode==1.)drift=level*acceleration/9.80665;
        else {
            for(int j=0;j<taps;++j)drift+=history[j]*(model.w[j]+level*model.w[j+taps]);
        }
        return reading-std::clamp(drift,-.55*level,.55*level);
    }
};
}
extern "C" int d_innovation(int n,const double* data) {
    if(n!=1+2*innovation::taps)return 1;
    innovation::model=touch::unpack<innovation::Model>(data,n);return 0;
}
