// Disconnected or reverse-blocked pack, initial 50.4 V. This model takes no
// TVS credit. Time step convergence and energy conservation checked by run.py.
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <algorithm>
using namespace std;
constexpr double pi=3.141592653589793, rpm=2*pi/60, poles=7, flux=(8.27/270)/(1.5*7);
constexpr double L=16e-6,R=.0422,vd=.7,J=.0001;
struct Motor {
    double w, angle, i[3]={};
    double store() const {
        return .5*(J*w*w+L*(i[0]*i[0]+i[1]*i[1]+i[2]*i[2]));
    }
    double step(double h,double bus,double field,bool driven,double &shaft,double &loss,double &imax) {
        // Backward Euler solution of the three ideal diode pairs in series
        // with the phase R and L. Shift the neutral so that sum(i)=0.
        double emf[3], a[3], v=0, w0=w;
        double s=sin(angle), c=cos(angle);
        double wave[]={s, -.5*s-.8660254037844386*c, -.5*s+.8660254037844386*c};
        int hi=0,lo=0;
        for(int k=0;k<3;k++){
            emf[k]=poles*w*flux*field*wave[k];
            a[k]=L/h*i[k]+emf[k];
            if(a[k]>a[hi]) hi=k;
            if(a[k]<a[lo]) lo=k;
        }
        double gap=bus+2*vd;
        if(a[hi]-a[lo] > gap){
            int mid=3-hi-lo;
            v=(a[lo]+a[hi]-gap)/2;
            if(a[mid]<v) v=(a[hi]+a[lo]+a[mid]-gap)/3;
            else if(a[mid]>v+gap) v=(a[hi]+a[lo]+a[mid]-2*gap)/3;
        } else v=a[lo];
        double power=0, dc=0;
        for(int k=0;k<3;k++){
            i[k]=(a[k]-clamp(a[k],v,v+gap))/(L/h+R);
            imax=max(imax,abs(i[k]));
            dc+=max(i[k],0.);
            power+=emf[k]*i[k];
            loss+=h*(R*i[k]*i[k]+vd*abs(i[k]));
        }
        // For a driven shaft book the precise input energy. Otherwise the
        // model slows under the extracted power and ignores bearing drag.
        if(driven) shaft+=power*h;
        else w=sqrt(max(0., w*w-2*power*h/J));
        angle=remainder(angle+poles*(w+w0)*.5*h,2*pi);
        return dc;
    }
};
struct Branch {
    double amp=0, energy=0, ipeak=0, switchJ=0, diodeJ=0;
    bool on=false;
    int edges=0, wait=0;
    double step(double bus,double h,double signal,double high,double low,double r,
                double l,int delay,bool open){
        bool flip=on ? signal<=low : signal>=high;
        if(!open && flip){
            if(++wait>=delay){on=!on; wait=0; edges++;}
        } else wait=0;
        // Exact RL transition until the freewheel current reaches zero.
        const double ron=.006;
        double rs=r+(on?ron:0), tau=l/rs, target=(on?bus:-vd)/rs;
        double dt=on?h:min(h,tau*log1p(amp/(-target)));
        double k=exp(-dt/tau), a=amp-target;
        double integral=dt*target + a*tau*(1-k);
        double sq=target*target*dt+2*a*target*tau*(1-k)+a*a*tau*.5*(1-k*k);
        energy+=r*sq;
        if(on) switchJ+=ron*sq;
        else diodeJ+=vd*integral;
        amp=max(0.,target+a*k);
        ipeak=max(ipeak,amp);
        return on?integral/h:0.;
    }
};
int main(){
    double speed,duration,h,field,charge,initial,cap,esr,upper,lower,res,induct,delay,angle,offset;
    double upperB,lowerB,resB,inductB,delayB;
    int live,driven;
    while(scanf("%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%d%d%lf%lf%lf%lf%lf",
           &speed,&duration,&h,&field,&charge,&initial,&cap,&esr,&upper,&lower,&res,&induct,&delay,
           &angle,&offset,&live,&driven,&upperB,&lowerB,&resB,&inductB,&delayB)==22){
        Motor m[2]={{speed*rpm,angle},{speed*rpm,angle+offset}};
        for(auto &x:m) for(int k=0;k<3;k++) x.i[k]=initial*sin(x.angle-2*k*pi/3);
        Branch b[2];
        double v=50.4, bus=v, signal=v, peak=v, loss=0, shaft=0, dcmax=0, imax=0, low=1e9;
        double start=m[0].store()+m[1].store()+.5*cap*v*v, inject=0;
        double alpha=-expm1(-h/1.1e-6); // ~9.5 kOhm x 100 pF plus 16% stray allowance
        bool trip=false;
        int ticks=0, n=lround(duration/h);
        for(int j=0;j<n;j++){
            double current=0;
            if(charge>0){
                // Stress source emulating both active bridges. Do not claim
                // this simplified independent cutoff as an RTL or trip test.
                if(bus>=58.2){ if(++ticks*h>=6e-6) trip=true; }
                else ticks=0;
                if(!trip) current=charge;
                inject+=h*bus*current;
            } else {
                for(auto &x:m) current+=x.step(h,bus,field,driven,shaft,loss,imax);
            }
            dcmax=max(dcmax,current);
            signal+=alpha*(bus-signal);
            current-=b[0].step(bus,h,signal,upper,lower,res,induct,ceil(delay/h),live<1);
            current-=b[1].step(bus,h,signal,upperB,lowerB,resB,inductB,ceil(delayB/h),live<2);
            v+=h*current/cap;
            loss+=h*current*current*esr;
            bus=v+esr*current;
            peak=max(peak,bus);
            if(b[0].edges) low=min(low,bus);
        }
        double e=m[0].store()+m[1].store()+.5*cap*v*v+loss;
        for(auto &x:b) e+=x.energy+x.diodeJ+x.switchJ;
        e+=.5*(induct*b[0].amp*b[0].amp+inductB*b[1].amp*b[1].amp);
        printf("%.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %d %.9g %.9g %.9g %.9g\n",
               peak,low,v,m[0].w/rpm,dcmax,imax,b[0].ipeak,b[0].energy,b[1].energy,
               b[0].switchJ,b[0].diodeJ,b[0].edges/(2*duration),e-start-shaft-inject,shaft+inject,trip,
               b[1].ipeak,b[1].switchJ,b[1].diodeJ,b[1].edges/(2*duration));
    }
}
