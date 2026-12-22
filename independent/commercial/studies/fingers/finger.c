// SPDX-License-Identifier: MIT
// One powered finger pressing one object. Everything is referred to the pad:
// newtons, metres, kilograms. The friction law is a C port of BAM model m6
// (Rhoban/bam a3d02da, Apache-2.0, bam/model.py compute_frictions); the test
// suite compares it with the vendor's own Python.
#include <math.h>
#include <stdint.h>
#include <string.h>
#define N_TRACE 20000
typedef struct {            // actuator, true unit
  double kt, R, V, J, fb, fs, lm, le, lms, les, lmq, leq, vs, al, visc;
  double steps;             // N per effort step, 0 = continuous
  double qpos;              // output angle per encoder count, rad (0 = continuous)
  double lever, backlash;   // m, m at the pad
  double current_mode;      // 1: torque does not fall with speed
  double umax;              // N, authority limit used by the controller
  double cog, cogn;         // N peak at the pad, cycles per metre of pad travel
  double off, noise;        // N, constant and random effort error
  double Ts, delay;         // s, host update period and measure-to-act delay
  double slew;              // N/s, how fast the drive may change its output voltage (0 = no limit)
} Act;
typedef struct {            // what the controller believes
  double fscale, gain;      // friction and torque-constant estimate / truth
  double sensor;            // 1 if a pad force sensor is fitted
  double soff, sgain, snoise, stau, ksn, skinn;
} Cal;  // ksn, skinn: nominal spring rate and skin give, all the controller may know
typedef struct { double ks, mf, gap, d1, p, creep, tcreep, cc, skin; } World;
typedef struct { double ki, kp, kx, kd, fc, dith, dn, va, thr, est, react; } Law;  // dith: multiple of estimated friction. dn: updates per dither half wave
typedef struct { double T, sched[24]; int n; int kind; double a[8]; } Task;
typedef struct { double ok, peak, e1, e2, e3, t1, detect, heat; } Out;

static uint64_t rs; static double ru(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (rs>>11)*(1.0/9007199254740992.0);}
static double rn(void){return sqrt(-2*log(ru()+1e-300))*cos(6.283185307179586*ru());}
static double sgn(double x){return (x>0)-(x<0);}

// The drive's own output ramp (Dynamixel PWM Slope): one time step towards the command.
double ramp(double now,double want,double slew,double dt){
  if(slew<=0)return want; double m=slew*dt,d=want-now; return now+(d>m?m:d<-m?-m:d);
}
double friction(const Act*a,double tm,double te,double w){   // N.m limit, viscous part excluded
  double g=fabs(te*a->le-tm*a->lm), gs=fabs(te*a->les-tm*a->lms);
  double s=(a->fs!=0||a->lms!=0||a->les!=0||a->leq!=0||a->lmq!=0)?exp(-pow(fabs(w/a->vs),a->al)):0;
  double f=a->fb+g+s*a->fs+gs*s;
  if(sgn(te)!=sgn(tm)){
    double A=fabs(te),B=fabs(tm);
    f+=s*((A<B)*a->leq*te*te+(A>B)*a->lmq*tm*tm);
  }
  return f;
}
// Soft fingertip skin (skin*sqrt(F) metres) in series with the object, which is
// d1*sqrt(F) for p=2 or d1*F for p=1. Both invert in closed form.
double contact(const World*w,double d){
  if(d<=0)return 0;
  if(w->p>1.5){double q=d/(w->d1+w->skin);return q*q;}
  if(w->skin<=0)return d/w->d1;
  double q=2*d/(w->skin+sqrt(w->skin*w->skin+4*w->d1*d)); return q*q;
}
// effort (N) at which the drive just starts to press harder / just lets go, at load F
static double edge(const Act*a,double F,int up,double fsc){
  double lo=up?F:-F-2*a->fb/a->lever, hi=up?4*F+4*(a->fb+a->fs)/a->lever:F;
  for(int i=0;i<40;i++){double m=(lo+hi)/2; double f=fsc*friction(a,m*a->lever,-F*a->lever,0)/a->lever;
    double g=up?m-F-f:F-m-f; if(up){if(g>0)hi=m;else lo=m;}else{if(g>0)lo=m;else hi=m;}}
  return (lo+hi)/2;
}
// piecewise target: rows of (time, value), linear between
static double target(const Task*k,double t){
  int n=k->n; const double*s=k->sched; if(t<=s[0])return s[1];
  for(int i=1;i<n;i++) if(t<=s[2*i]){double t0=s[2*i-2],t1=s[2*i];return t1<=t0?s[2*i+1]:s[2*i-1]+(s[2*i+1]-s[2*i-1])*(t-t0)/(t1-t0);}
  return s[2*n-1];
}
// kinds: 0 hold/ramp windows only, 1 track sine, 2 slip, 3 moving obstacle
int run(const Act*a,const Cal*c,const World*w,const Law*L,const Task*k,uint64_t seed,double dt,
        Out*o,double*win,int nwin,double*wout,double*trace,int ntr){
  rs=seed*2654435761u+88172645463325252ull; for(int i=0;i<8;i++)ru();
  double Lm=a->lever,M=a->J/(Lm*Lm),xm=0,vm=0,xf=0,vf=0,xc=0,Fc=0;
  double cs=2*0.25*sqrt(w->ks*w->mf);            // series spring damping, ratio 0.25 (estimate)
  double u=0,uq=0,ucmd=0,tnoise=0,err=0,uhold[64]; int hw=0; memset(uhold,0,sizeof uhold);
  double xref=0,xqold=0,vh=0,Fm=0,Ff=0; int contact_seen=0,dir=1; double Fr0=0; int dsgn=1;
  double phase=ru()*6.283; double tnext=0; const int nd=(int)floor(a->delay/a->Ts);
  double fracd=a->delay-nd*a->Ts, tact=-1,upend=0;
  int retreat=0,alarm=0,dcount=0; double talarm=-1,tcontact=-1,tdet=-1; double Fslip=0;
  double vo=0,slide=0,Tsh=0,Tf=0,Tb=0,mu=0; int slipping=0,cnt=0,cslip=0;  // separate counters: sharing one silenced the slip alarm
  double tlast=-1;
  double peak=0,heat=0,maxgapx=0; o->t1=-1;
  double sw[16]={0},smin[16],smax[16];long sn[16]={0}; for(int i=0;i<16;i++){smin[i]=1e9;smax[i]=-1e9;}
  double se=0,pe=0;long ne=0; double clear_since=-1;
  double Tend=k->T; long nst=(long)(Tend/dt+0.5); double wall=k->kind==3?w->gap:w->gap;
  double qp=a->qpos*Lm, uunit=a->steps>0?a->steps:0;  // N per effort step
  for(long n=0;n<nst;n++){
    double t=n*dt;
    // ---- controller, sees only quantised angle, noisy force, its own command
    if(t>=tnext-1e-12){
      tnext+=a->Ts;
      double xq=qp>0?floor(xm/qp)*qp:xm;
      double vraw=(xq-xqold)/a->Ts; xqold=xq; vh+=0.4*(vraw-vh);
      Fm=c->sensor>0?Ff*c->sgain+c->soff+c->snoise*rn():0;
      double Fr=target(k,t); if(k->kind==1&&t>k->a[0])Fr+=k->a[1]*sin(6.283185307*k->a[2]*(t-k->a[0]));
      if(k->kind==2){
        double Tm=Tf+1.5*c->snoise*rn();                // shear channel, only read when a sensor is fitted
        if(t>k->a[0]-0.05&&t<k->a[0]-0.002)Tb+=0.1*(Tm-Tb); else if(t<=k->a[0]-0.05)Tb=Tm;
        if(c->sensor>0&&!alarm&&t>k->a[0]-0.02){cslip=(Tm<Tb-(0.06*Tb+0.01))?cslip+1:0; if(cslip>=2){alarm=1;talarm=t;
          double mue=Tm/fmax(Fm,0.1); Fslip=fmin(1.15*Tb/fmax(mue,0.05),7.0);} }
        if(alarm)Fr=Fslip;
      }
      double dF=(Fr-Fr0)/a->Ts; if(Fr>Fr0+1e-9)dir=1; else if(Fr<Fr0-1e-9)dir=-1; Fr0=Fr;
      double vref,ub;
      if(k->kind==3&&!retreat){                 // travel, looking for contact
        vref=k->a[0]; xref+=vref*a->Ts;
        double eff=u-0; double fr=c->fscale*(a->fb+a->fs)/Lm+ (a->current_mode?0:0);
        // Without a pad sensor: effort above what free motion should need, or progress falling behind.
        int hit=c->sensor>0?(Fm>L->thr):((eff-fr>L->thr&&t>0.03)||(t>0.03&&xref-xq>L->thr*1e-3*2));
        cnt=hit?cnt+1:0; if(cnt>=(c->sensor>0?1:2)){retreat=1;tdet=t;xref=xq;}
        ub=L->kx*(xref-xq)+L->kd*(vref-vh)+fr*L->fc;
        if(xref>k->a[1]+0.0005)xref=k->a[1]+0.0005;
      } else if(retreat||Fr<=-1){               // open the finger
        if(!retreat){retreat=2;xref=xq;}
        vref=-0.10; xref+=vref*a->Ts; if(xref<-0.003){xref=-0.003;vref=0;}
        ub=L->kx*(xref-xq)+L->kd*(vref-vh)-c->fscale*(a->fb+a->fs)/Lm*L->fc*(vref<0);
      } else if(c->sensor>0){                   // force loop drives a moving position reference
        double e=Fr-Fm;
        // Two readings above 6 mN mean touching. Five below 3 mN mean it was noise or has let go.
        if(!contact_seen){cnt=Fm>0.006?cnt+1:0; if(cnt>=2){contact_seen=1;cnt=0;}}
        else {cnt=Fm<0.003?cnt+1:0; if(cnt>=5){contact_seen=0;cnt=0;}}
        vref=contact_seen?L->ki*e:L->va; double vl=contact_seen?0.08:L->va;
        vref=fmax(-vl,fmin(vl,vref)); 
        // Travel needed per newton: own spring and skin are known, the object is a tuned guess.
        double give=1/c->ksn+(c->skinn+L->est)/(2*sqrt(fmax(Fr,0.01))); if(contact_seen)vref+=dF*give;
        if(alarm&&!slipping){slipping=1;xref+=L->react*(Fslip-Fm)*give;}
        xref+=vref*a->Ts; double lead=(6.0+a->umax*0.5)/fmax(L->kx,1); xref=fmax(xq-lead,fmin(xq+lead,xref));
        double fr=c->fscale*(friction(a,Fr*Lm,-Fr*Lm,0))/Lm;
        ub=Fr*(contact_seen!=0)+L->kp*e*contact_seen+L->kx*(xref-xq)+L->kd*(vref-vh)+L->fc*fr*tanh(vref/(L->thr*1e-3));
      } else {                                  // no sensor: position loop with a calibrated effort limit
        xref+=L->va*a->Ts; double lead=20/fmax(L->kx,1); xref=fmin(xq+lead,xref);
        // Extra effort is allowed until progress stops, so friction error cannot stall the approach.
        if(!contact_seen){cnt=(t>0.02&&vh<0.4*L->va)?cnt+1:0; if(cnt>=3&&xref-xq>L->thr*1e-3)contact_seen=1;}
        double lim=edge(a,fmax(Fr,0),dir>0,c->fscale); lim=Fr+L->fc*(lim-Fr)+(contact_seen?0:L->react);
        ub=L->kx*(xref-xq)+L->kd*(L->va-vh); if(ub>lim)ub=lim; if(ub<-lim-1)ub=-lim-1;
      }
      if(++dcount>=L->dn){dcount=0;dsgn=-dsgn;} if(L->dith>0)ub+=dsgn*L->dith*c->fscale*friction(a,fmax(Fr,0)*Lm,-fmax(Fr,0)*Lm,0)/Lm;
      ub=fmax(-a->umax,fmin(a->umax,ub)); u=ub;
      // Voltage-driven servos lose effort with speed. Add it back from the measured speed.
      if(!a->current_mode)ub+=0.8*a->kt*a->kt/a->R/(Lm*Lm)*vh;
      ub/=c->gain; double full=a->current_mode?1e9:a->kt*a->V/a->R/Lm; ub=fmax(-full,fmin(full,ub));
      hw=(hw+1)&63; uhold[hw]=ub; upend=uhold[(hw-nd)&63]; tact=t+fracd;
    }
    if(tact>=0&&t>=tact-1e-12){ucmd=upend;tact=-1;}
    // Drive error is redrawn every millisecond whatever the host does, so a faster host cannot average it away for free.
    if(t>=tnoise-1e-12){tnoise+=1e-3;err=a->off+a->noise*rn();}
    double want=ucmd+err; if(uunit>0)want=floor(want/uunit+0.5)*uunit;
    uq=ramp(uq,want,a->slew,dt);
    // ---- physics
    double w_=vm/Lm; double tm=uq*Lm; if(!a->current_mode)tm-=a->kt*a->kt/a->R*w_;
    if(a->cog!=0)tm+=a->cog*Lm*sin(a->cogn*xm+phase);
    double iq=tm/a->kt; heat+=iq*iq*a->R*dt;
    double s=xm-xf,Fs; if(s>0)Fs=w->ks*s+cs*(vm-vf); else if(s<-a->backlash)Fs=w->ks*(s+a->backlash)+cs*(vm-vf); else Fs=0;
    if((s>0&&Fs<0)||(s<-a->backlash&&Fs>0))Fs=0;
    double net=tm/Lm-Fs,lim=(friction(a,tm,-Fs*Lm,w_)+a->visc*fabs(w_))/Lm;
    double stop=-(M*vm/dt+net); double fr=fmax(-lim,fmin(lim,stop));
    vm+=dt*(net+fr)/M; xm+=dt*vm;
    double g=wall,d=xf-g-xc; double Fe=contact(w,d); xc+=dt*(w->creep*fmax(d,0)-xc)/w->tcreep; if(xc<0)xc=0;
    Fc=d>0?fmax(0,Fe+w->cc*Fe*vf):0;
    // a light return spring keeps the finger against the drive side of the play
    vf+=dt*(Fs-Fc-0.02)/w->mf; xf+=dt*vf;
    Ff+=dt*(Fc-Ff)/c->stau;
    if(Fc>peak)peak=Fc;
    if(Fc>0&&tcontact<0)tcontact=t;
    if(Fc>0)clear_since=-1; else if(clear_since<0)clear_since=t;
    if(k->kind==1&&t>k->a[0]+1/k->a[2]){double e=Fc-(1+k->a[1]*sin(6.283185307*k->a[2]*(t-k->a[0])));se+=e*e;ne++;if(fabs(e)>pe)pe=fabs(e);}
    if(k->kind==2){                             // two mirrored fingers carry a[1] newtons of weight
      double W=k->a[1]/2; mu=t<k->a[0]?k->a[2]:k->a[3];
      if(t>k->a[0]-0.1){double cap=mu*Fc; if(vo>0||cap<W){Tsh=cap; vo+=dt*(W-cap)/(k->a[1]/9.80665/2); if(vo<0)vo=0; slide+=dt*vo; if(vo>1e-3)tlast=t;} else Tsh=W;}
      else Tsh=W;
      Tf+=dt*(Tsh-Tf)/c->stau;
    }
    if(xf>maxgapx)maxgapx=xf;
    if(k->kind==3&&o->t1<0&&xf>=k->a[1])o->t1=t;
    for(int i=0;i<nwin;i++)if(t>=win[2*i]&&t<win[2*i+1]){sw[i]+=Fc;sn[i]++;if(Fc<smin[i])smin[i]=Fc;if(Fc>smax[i])smax[i]=Fc;}
    if(trace&&n%((nst/ntr)+1)==0){long j=n/((nst/ntr)+1);if(j<ntr){trace[5*j]=t;trace[5*j+1]=Fc;trace[5*j+2]=Fm;trace[5*j+3]=xm;trace[5*j+4]=k->kind==2?slide:uq;}}
    if(!(fabs(xm)<1))return -1;
  }
  for(int i=0;i<nwin;i++){wout[3*i]=sn[i]?sw[i]/sn[i]:0;wout[3*i+1]=smin[i];wout[3*i+2]=smax[i];}
  o->peak=peak;o->e1=ne?sqrt(se/ne):0;o->e2=pe;o->e3=k->kind==2?slide:clear_since;o->detect=k->kind==2?talarm:tdet;
  if(k->kind==2)o->t1=tlast;
  o->ok=tcontact;o->heat=heat/Tend;
  return 0;
}
