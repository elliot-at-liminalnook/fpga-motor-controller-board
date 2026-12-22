// Low-side replenishment of an independent floating gate supply.
// Values on the rising and falling plateaux are constant per segment.
// The diode conducts only in the available low-side interval.
#include <math.h>
#include <stddef.h>

static double current(double x,const double *tab){
    for(int k=3;k>=0;k--){
        const double *s=tab+3*k;
        if(x>=s[1])return s[0]+(x-s[1])/s[2];
    }
    return 0.;
}

static double solve(double x,double load,double nf,double ns,const double *tab){
    // x = available voltage minus capacitor voltage.
    // C dx/dt = bias - diode current. Each piece is an exponential.
    if(current(x,tab)>load){
        for(int k=3;k>=0;k--){
            const double *s=tab+3*k;
            if(x<=s[1])continue;
            double target=s[1]+s[2]*(load-s[0]);
            double next=target+(x-target)*exp(-ns/(nf*s[2]));
            if(next>=s[1])return next;
            ns-=nf*s[2]*log((x-target)/(s[1]-target));
            x=s[1];
        }
    } else {
        if(x<tab[1]){
            if(load<=0.||x+ns*load/nf<=tab[1])return x+ns*load/nf;
            ns-=(tab[1]-x)*nf/load;
            x=tab[1];
        }
        for(int k=0;k<4;k++){
            const double *s=tab+3*k;
            if(k<3&&x>=s[4])continue;
            double target=s[1]+s[2]*(load-s[0]);
            double next=target+(x-target)*exp(-ns/(nf*s[2]));
            if(k==3||next<=s[4])return next;
            ns-=nf*s[2]*log((target-x)/(target-s[4]));
            x=s[4];
        }
    }
    return x;
}

int replenishment(int n,const double *table,const double *data,double *response,
                  double volts,double nf,double load){
    if(n<1||!table||!data||!response||nf<=0.||load<0.||volts<=0.)return -1;
    for(int i=0;i<n;i++){
        const double *p=data+3*i;
        double *q=response+4*i;
        double charge=p[0],window=p[1],source=p[2];
        if(charge<0.||window<=0.||source<=0.)return -2;
        double low=volts-charge/nf;
        double a=source-low;
        double b=solve(a,load,nf,window,table);
        volts=source-b;
        q[0]=low;
        q[1]=volts;
        q[2]=fmax(current(a,table),current(b,table));
        q[3]=load+(a-b)*nf/window;
        if(!isfinite(volts)||q[3]<-1.e-10||q[3]>q[2]+1.e-10)return -3;
    }
    return 0;
}
