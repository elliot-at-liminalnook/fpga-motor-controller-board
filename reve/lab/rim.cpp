// Independent, separate, delayed two-bit motion observation.
// No true angle, event time or installed geometry enters er_test().
#include "../../reve/controller/rim.h"
#include <cmath>
#include <numbers>

namespace rim_test {
struct Trace {
    double shift,age,onset,static_A;
    unsigned loss,enabled,prior;
    ERim detector;
    const double *error;
    double *record;
    double previous,entered;
    int denied() const {return enabled && detector.error;}
    unsigned read(unsigned sample,double angle){
        if(!sample)previous=entered=angle;
        double delayed=angle+age*(previous-angle);
        previous=angle;
        double tick=(delayed-entered)*(384./(2.*std::numbers::pi))+shift;
        int cross=int(std::floor(tick));
        auto at=[&](int k){return k+error[(k%384+384)%384];};
        while(tick<at(cross))--cross;
        while(tick>=at(cross+1))++cross;
        unsigned quad=unsigned(cross)&3u;
        return quad^(quad>>1);
    }
    void put(unsigned frame,unsigned count,int sign,double angle){
        unsigned now=read(frame,angle);
        unsigned valid=1,step=frame;
        if(frame>=onset){
            if(loss==1u)now=prior;
            if(loss==2u)now=((now>>1)&1u)|((now&1u)<<1);
            if(loss==3u && frame==onset)now=prior^3u;
            if(loss==4u)valid=0;
            if(loss==5u)step++;
        }
        unsigned native=sign<0?(3200u-count)%3200u:count;
        prior=now;
        ERimRead obs{step,valid,native,now};
        er_test(&detector,&obs);
        double *r=record+7*frame;
        r[0]=now;r[1]=native;r[2]=detector.positive;r[3]=detector.negative;
        r[4]=detector.error;r[5]=step;r[6]=valid;
    }
};
inline thread_local Trace fixture{};
}

extern "C" void assign_ring(const double *inputs,double *outputs) {
    auto &z=rim_test::fixture;
    z={};
    z.shift=inputs[0];z.age=inputs[1];z.onset=inputs[2];z.static_A=inputs[3];
    z.loss=unsigned(inputs[4]);z.enabled=unsigned(inputs[5]);
    z.error=inputs+6;
    z.record=outputs;
}
