/* Exact constant-power interval propagation of a bank of uncoupled
   first-order temperature responses. Modes share a heat source. */
#include <math.h>
#include <stddef.h>

int repeated(unsigned width, unsigned modes, unsigned n, unsigned l, unsigned gap,
             double dt, const double *rc, const double *heat, double *values) {
    if(width>8 || !width || !n || !l || dt<=0. || !isfinite(dt) || !modes ||
        modes>128 || gap>100000 || n>300000 || l>90000)return -1;
    const double *low=heat+n*width;
    for(unsigned m=0;m<modes;m++){
        double r=rc[2*m],tau=rc[2*m+1];
        if(!(r>=0. && tau>=0. && isfinite(tau+r)))return -2;
        double delta=tau>0.?-dt/tau:-INFINITY;
        double a=exp(delta),b=-r*expm1(delta);
        double span=(double)n+(double)gap*l;
        double rest=gap? exp(delta*((double)gap*l)):1.;
        double amount=gap?-expm1(delta*((double)gap*l)):0.;
        double last=gap>1?exp(delta*((double)(gap-1)*l)):1.;
        double y[8]={0.},base[8]={0.},after[8],final[8];
        /* Find the fixed point of P then L repeated gap times. */
        for(unsigned k=0;k<n;k++)
            for(unsigned j=0;j<width;j++)
                y[j]=a*y[j]+b*heat[k*width+j];
        for(unsigned k=0;k<l;k++)
            for(unsigned j=0;j<width;j++)
                base[j]=a*base[j]+b*low[k*width+j];
        for(unsigned j=0;j<width;j++){
            base[j]/=-expm1(l*delta);
            y[j]=(rest*y[j]+amount*base[j])/(-expm1(delta*span));
        }
        for(unsigned k=0;k<n;k++)
            for(unsigned j=0;j<width;j++){
                y[j]=a*y[j]+b*heat[k*width+j];
                values[k*width+j]+=y[j];
            }
        /* The low block repeats many times. Each mode approaches the
           steady low block monotonically at each point of the block.
           The envelope bounds sums with different signs of approach. */
        for(unsigned j=0;j<width;j++){
            after[j]=y[j];
            final[j]=base[j]+last*(y[j]-base[j]);
        }
        for(unsigned k=0;k<l;k++)
            for(unsigned j=0;j<width;j++){
                double v=b*low[k*width+j];
                after[j]=a*after[j]+v;
                final[j]=a*final[j]+v;
                values[(n+k)*width+j]+=after[j];
                values[(n+l+k)*width+j]+=final[j];
                values[(n+2*l+k)*width+j]+=fmax(after[j],final[j]);
            }
    }
    return 0;
}
