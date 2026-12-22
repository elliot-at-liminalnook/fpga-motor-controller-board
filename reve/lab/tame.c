/* Test the profile builder against an independent complex calculation. */
#include "../controller/tame.h"

unsigned table_test(float *out,float beta,float amp,float turn,float bound,
                    float ohms,float back,float lq,const float *h,unsigned mode) {
    EPlan d={0};
    d.p.cycle.drive.ceiling=60.f;
    d.p.cycle.drive.back=back;
    d.p.motion.q=lq;
    d.p.cycle.field.mode=mode;
    d.p.cycle.field.ohms=ohms;
    for(unsigned j=0;j<4;++j)
        d.p.cycle.field.c[j]=e_xy(h[2*j],h[2*j+1]);
    d.margin=bound;
    if(!et_blend(&d,turn,amp,beta))return 0;
    for(unsigned j=0;j<=EP_LUT;++j)out[j]=d.shape[j].goal;
    return EP_LUT+1;
}
