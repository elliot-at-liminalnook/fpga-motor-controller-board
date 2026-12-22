// Use the prior piecewise exact charging solution including bias, with
// one optional upper stop. The charge packet is removed before recovery.
#include "floating.c"

int regulated(int n,const double *tab,const double *input,double *out,
              double start,double cap,double bias,double limit) {
    if(start>limit || cap<=0. || n<1)return -1;
    for(int i=0;i<n;i++) {
        const double *p=input+3*i;
        double *v=out+5*i;
        double z[4];
        if(replenishment(1,tab,p,z,start,cap,bias))return -2;
        double excess=fmax(0.,z[1]-limit);
        start=z[1]-excess;
        v[0]=z[0];
        v[1]=start;
        v[2]=z[2];
        v[3]=z[3]*p[1]-cap*excess;
        v[4]=cap*excess;
    }
    return 0;
}
