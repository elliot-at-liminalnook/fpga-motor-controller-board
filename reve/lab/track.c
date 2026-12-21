#include "../controller/track.h"
/* Bulk interface to the same bounded function used in feedback. */
int evaluate(const ETracker *p, unsigned int n, const EAngleArrival *r,
             unsigned int first, float back, float *x) {
    if(!p || !n || n>2000000u || !r || !x || !e_table_valid(p))return -1;
    ETrackState s={0};
    for(unsigned i=0;i<n;i++) {
        EEstimate out;
        unsigned f=e_track(p,&s,&r[i],first+50u*i,back,&out);
        x[0]=out.axis.x;
        x[1]=out.axis.y;
        x[2]=out.shaft;
        x[3]=out.turn;
        x[4]=out.residual;
        x[5]=(float)f;
        x+=6;
    }
    return 0;
}

void check_units(float *result,int n) {
    for(int k=0;k<n;++k) {
        EPair v=e_unit(256.f*k/(n-1)-128.f);
        *result++=v.x;
        *result++=v.y;
    }
}
