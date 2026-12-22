#include "../controller/fall.h"
int diagnostic(const double *data,unsigned height,unsigned width,double *out,unsigned fields){
    if(width!=6u || !height || fields!=12u || !data || !out)return 1;
    EFall s={0};
    for(unsigned i=0;i<height;i++){
        const double *d=data+i*width;
        EShear x={i,(unsigned)d[1],(unsigned)d[2],(unsigned)d[3],
                  (unsigned)d[4],(unsigned)d[5],(float)d[0]};
        EDescent z;
        unsigned status=efall(&s,&x,&z);
        double values[]={status,z.ready,z.fast,z.guarded,z.speed_mms,z.um,
                         z.forecast_mms,z.forecast_um,z.lower,z.upper,s.reference,s.n};
        for(unsigned j=0;j<fields;j++)out[fields*i+j]=values[j];
    }
    return 0;
}
