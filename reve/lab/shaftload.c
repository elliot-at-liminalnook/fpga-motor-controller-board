/* Reduced drive with instrument noise, angle error and a lagged torque response. */
#include "shaftload.h"
int el_reduce(int n,int sub,const ELesson *p,const EFly *motor,const double *trajectory,
        const double *noise,double *out){
    if(n<1||n>4000||sub<1||sub>64||motor->inertia<=0.)return -1;
    ELearner state={0};
    EDisk z={0};
    double dt=.0005/sub,current=0.,last=0.,base=0.;
    double fraction=1.-exp(-dt/.00012);
    for(int i=0;i<n;++i){
        double at=z.x-z.v*.00016;
        double coded=at+noise[4*i]+motor->readout*sin(motor->phase+4.*at);
        double q=6.283185307179586/16384.;
        double sensor=nearbyint(coded/q)*q;
        if(!i)base=sensor;
        sensor=(sensor-base)*motor->direction;
        float cmd=0.f;
        int stop=el_command(p,&state,(unsigned)i,trajectory+4*i,sensor,&cmd);
        if(stop)return stop;
        double x=z.x,v=z.v,y=0.;
        for(int j=0;j<sub;j++){
            double old=current;
            current+=fraction*(cmd-current);
            double mean=cmd+(old-cmd)*(.00012/dt)*fraction;
            double effort=motor->K*mean;
            el_step(motor,&z,dt*(i*sub+j),dt,effort);
            z.worst=fmax(z.worst,fabs(current));
            y+=mean/sub;
            if(fabs(z.x)>1.05||fabs(z.v)>32.||z.worst>motor->grant_A)return 10;
        }
        double measured=(y*.9+last*.1)*motor->proxy+noise[4*i+1];
        double effort=measured*p->torque_per_amp;
        last=y;
        el_write(out+LAB_FIELDS*i,&z,x,v,sensor,y*motor->K,cmd,effort,measured,0.,
                 0.,sensor-x,0.);
    }
    return 0;
}
