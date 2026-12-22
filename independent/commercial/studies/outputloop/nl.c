// Time-domain joint with friction, play, saturation, quantizers and delay. OUR SIMULATION.
// cc -O2 -shared -fPIC nl.c -lm. Rotor --(play, spring k, damper d)-- link (locked, or inertia jl on a contact spring ke).
#include <math.h>
#include <string.h>
typedef struct {
  double jm,k,d,gap,ff,fl,presl;        // rotor inertia, spring, damper, total play, fixed and load friction, presliding travel
  double jl,ke,de; double locked;       // link and contact
  double fc,peak,wmax;                  // current loop, peak torque, no-load speed
  double h,td,fs,lsb,enc;               // sample period, delay, sensor pole, torque LSB, rotor encoder LSB
  double mode;                          // 0 rotor-damping only, 1 torque feedback on sensor, 2 on spring stretch from encoders
  double kp,ki,kd,fd;                   // discrete gains as in lin.Loop.pid
  double bias,amp,freq,t_settle,cycles,dt,bv,renc; // request bias + amp*sin; bv extra rotor-speed damping in feedback modes, read from a rotor encoder of step renc
  double hb,fbv,dist;                   // hb>0: that damping runs inside the drive every hb, one hb late, filter fbv, in every mode. dist: disturbance torque on the rotor, amp dist, same sine
} P;
static double q(double x,double l){return l>0?l*floor(x/l+.5):x;}
// out: gain re, im (output fundamental / amp), mean, rms residual, peak |u|, request-tracking rms
int run(const P*p,double*out,double*trace,int ntr){
  double qm=0,wm=0,ql=0,wl=0,tm=0,sn=0,z=0,I=0,x=0,xr=0,t=0,uh=0,W=2*M_PI*p->freq;
  double dt=p->dt; int nh=(int)lround(p->h/dt),nd=(int)lround(p->td/dt); static double buf[1<<16],bfd[1<<12]; memset(buf,0,sizeof buf); memset(bfd,0,sizeof bfd);
  int nb=p->hb>0?(int)lround(p->hb/dt):0; double ab=exp(-2*M_PI*p->fbv*p->hb),xb=0,ub=0;
  double T=p->t_settle+p->cycles/p->freq,a=exp(-2*M_PI*p->fd*p->h),lk=exp(-2*M_PI*.05*p->h),ac=exp(-2*M_PI*p->fc*dt),as=exp(-2*M_PI*p->fs*dt);
  long n=(long)(T/dt),n0=(long)(p->t_settle/dt); double c=0,s=0,m=0,ss=0,pk=0,er=0; long N=0; int tr=0; long every=ntr?n/ntr+1:0;
  if(nd>=(1<<16)||nb>=(1<<12))return 1;
  qm=p->bias/p->k+(p->bias>0?p->gap/2:p->bias<0?-p->gap/2:0); tm=sn=uh=p->bias; for(int i=0;i<(1<<16);i++)buf[i]=p->bias;
  if(!p->locked&&p->ke>0){ql=p->bias/p->ke;qm+=ql;}
  for(long i=0;i<n;i++){ t=i*dt;
    double r=p->bias+(p->amp)*sin(W*t);
    double dq=qm-ql,e=dq>p->gap/2?dq-p->gap/2:dq<-p->gap/2?dq+p->gap/2:0,tg=0;
    if(e!=0){tg=p->k*e+p->d*(wm-wl); if(tg*e<0)tg=0;}
    if(i%nh==0){ double u;
      if(p->mode==0){double y=q(qm,p->enc); double v=(1-a)/p->h*(y-x); x=a*x+(1-a)*y; if(i==0)v=0; u=r-p->kd*v;}
      else {double y=p->mode==1?q(sn,p->lsb):p->k*(q(qm,p->enc)-q(ql,p->enc)); double er_=r-y;
        double un=r+p->kp*er_+p->ki*p->h*er_+p->ki*p->h*lk*I+p->kd*(1-a)/p->h*(er_-x);
        if(fabs(un)<p->peak||un*er_<0)I=lk*I+er_; else I=lk*I; x=a*x+(1-a)*er_; u=un;
        if(p->bv>0&&!nb){double yr=q(qm,p->renc),b=exp(-2*M_PI*1000*p->h),v=(1-b)/p->h*(yr-xr); xr=b*xr+(1-b)*yr; if(i==0)v=0; u-=p->bv*v;}}
      uh=u; }
    if(nb&&i%nb==0){double y=q(qm,p->renc); if(i==0)xb=y; ub=p->bv*(1-ab)/p->hb*(y-xb); xb=ab*xb+(1-ab)*y;}
    buf[i&65535]=uh; double u=buf[(i-nd)&65535]; if(nb){bfd[i&4095]=ub; u-=bfd[(i-nb)&4095];}
    double lim=p->peak, room=(p->wmax-fabs(wm))/(.2*p->wmax); if(room<1&&u*wm>0)lim*=room<0?0:room;
    if(u>lim)u=lim; if(u<-lim)u=-lim; if(i>=n0&&fabs(u)>pk)pk=fabs(u);
    tm=ac*tm+(1-ac)*u; sn=as*sn+(1-as)*tg;
    double Fc=p->ff+p->fl*fabs(tg),fr=0;
    if(Fc>0){double s0=Fc/p->presl,s1=.4*sqrt(s0*p->jm),dz=wm-fabs(wm)*z/p->presl; z+=dt*dz; if(z>p->presl)z=p->presl; if(z<-p->presl)z=-p->presl; fr=s0*z+s1*dz;if(fr>1.0001*Fc)fr=Fc;if(fr<-1.0001*Fc)fr=-Fc;}
    wm+=dt*(tm-tg-fr+p->dist*sin(W*t))/p->jm; qm+=dt*wm;
    if(!p->locked){wl+=dt*(tg-p->ke*ql-p->de*wl)/p->jl; ql+=dt*wl;}
    if(!(fabs(qm)<1e6))return 2;
    if(i>=n0){c+=tg*cos(W*t);s+=tg*sin(W*t);m+=tg;ss+=tg*tg;er+=(tg-r)*(tg-r);N++;}
    if(every&&i%every==0&&tr<ntr){trace[4*tr]=t;trace[4*tr+1]=r;trace[4*tr+2]=tg;trace[4*tr+3]=u;tr++;}
  }
  double A=p->amp?p->amp:1; m/=N; double Re=2*s/N,Im=2*c/N; out[0]=Re/A;out[1]=Im/A;out[2]=m;
  double res=ss/N-m*m-.5*(Re*Re+Im*Im); out[3]=sqrt(res>0?res:0);out[4]=pk;out[5]=sqrt(er/N); return 0;
}
