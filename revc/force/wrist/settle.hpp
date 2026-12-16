#pragma once

namespace stylus {
// Use the preceding estimator output. Never use ground truth or a future sample.
struct Request {
    int begin=0,latest=0,dwell=0,quiet=0,minimum=0,next=-1,count=0;
    double band=0.,still=0.;
    void load(std::istream& in,int n) {
        if(!(in>>begin>>latest>>dwell>>quiet>>minimum>>band>>still) ||
           begin<0 || latest>=n || latest<begin+360 || dwell<360 ||
           latest+2*dwell+360>n || quiet<0 || quiet>latest-begin ||
           minimum<0 || minimum>latest-begin || band<=0. || still<=0.)
            throw std::invalid_argument("settled pressure");
    }
    template<class T>
    Action adjust(int j,Action a,const T& tool) {
        if(j<begin || quiet==0)return a;
        const auto& s=tool.servo;
        constexpr double unit=.00980665;
        if(next<0 && j<latest) {
            bool ready=s.arrived>=begin && s.phase==2 &&
                    std::abs(s.estimate-unit)<=band && std::abs(s.speed)<=still &&
                    tool.guard.denied<0;
            count=ready?count+1:0;
            if(count>=quiet && j>s.arrived+minimum)next=j;
        }
        if(next<0)a.target=j>=latest?-1.:unit;
        else if(j<next+dwell)a.target=1.25*unit;
        else if(j<next+2*dwell)a.target=unit;
        else a.target=-1.;
        return a;
    }
};
} // namespace stylus
