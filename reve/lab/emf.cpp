// Use exactly the same plant and acquisition loop as the encoder-only run.
#include "couple.cpp"
#include "../controller/motion.h"

extern "C" int estimate(const double *model,int cols,const ETracker *g,const EAngleArrival *arrival,
              const double *truth,const double *ideal,const double *requests,int n,int prep,
              unsigned clock,std::uint64_t seed,int fault,int begin,double *r,int nr,double *trace,int width,
              const double *choice,int fields,double *detail,int count) {
    if(fields!=11 || n<=0 || n>30000 || count!=11*n || !choice || !detail ||
       !(choice[9]>=0. && choice[9]<=3.))return -8;
    EMotion settings{float(choice[0]),float(choice[1]),float(choice[2]),float(choice[3]),
       float(choice[4]),float(choice[5]),float(choice[6]),float(choice[7]),float(choice[8]),
       unsigned(choice[9]),float(choice[10])};
    if(!e_motion_valid(&settings))return -9;
    EMotionState state{};
    auto run=[&](const ECycle *p,ECycleState *h,const ECycleInput *in,ECycleOutput *out) {
        EMotionEvent reading{};
        unsigned z=e_move(p,h,in,out,&settings,&state,&reading);
        double *q=detail+11*(in->sequence-1);
        for(float a:{reading.estimated_V.x,reading.estimated_V.y,reading.transfer.x,reading.transfer.y,
               reading.previous_error,reading.encoder,reading.angular,reading.skew,reading.projection,
               float(reading.usable),float(reading.trimmed)})*q++=a;
        return z;
    };
    return with_driver(model,cols,g,arrival,truth,ideal,requests,n,prep,clock,seed,fault,begin,
                       r,nr,trace,width,run);
}
