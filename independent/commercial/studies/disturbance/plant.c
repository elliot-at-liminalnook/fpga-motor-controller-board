/* SPDX-License-Identifier: MIT
 * One geared joint, two masses, one external torque or a body it can hit.
 * All angles and torques are at the joint output. 40 kHz fixed step.
 *
 *   rotor side:  Jr qm'' = N kt i - friction(qm', load) - spring
 *   link side:   JL ql'' = spring - gravity cos(ql) + external - contact*lever
 *
 * The drive runs position control at 8 kHz through a first-order current loop.
 * Outputs are what a drive can report (current, encoder angle, filtered speed)
 * plus truth columns used only for scoring.
 */
#include <math.h>
#include <stdint.h>
#include <string.h>
#define DT 25e-6
#define SUB 5              /* 40 kHz / 8 kHz */

typedef struct {
  double N, kt, Jr, JL, k, d, bl;            /* gear, stiffness, damping, full play (rad) */
  double grav, gphase;
  double Fc, g, Fs, vs, B, Bn, pn;           /* Coulomb, load share, Stribeck, viscous, nonlinear viscous */
  double del[3], wt[3];                      /* presliding travel of up to three friction elements */
  double asym;                               /* friction differs by this share between directions */
  double rm, rphase, mo, mphase;             /* friction ripple once per motor turn, and at gear order mo */
  double tr;                                 /* additive torque ripple at order mo */
  double imax, ibw;                          /* current limit, current loop bandwidth Hz */
  double kp, kd, ffc, Jhat, Ghat;            /* controller */
  double vmax, amax, qlo, qhi, dwell;        /* reference moves */
  double enc_noise, enc_ecc, enc_lsb;        /* motor encoder, rotor radians */
  double pll_hz;
  double lever;
} joint;

typedef struct {
  double body_k, body_c, body_m, gap, t_wall;/* wall appears gap ahead of the link at t_wall */
  double delay; int64_t react;               /* reaction this long after first touch: 0 none, 1 current off, 2 hold, 3 retreat */
  double retreat;                            /* rad */
  double min_speed, max_speed;               /* wall appears after t_wall once |v| is between these */
} hit;

static uint64_t S;
static double u01(void){ S^=S<<13; S^=S>>7; S^=S<<17; return (S>>11)*(1.0/9007199254740992.0); }
static double gauss(void){ double a=u01()+1e-300,b=u01(); return sqrt(-2*log(a))*cos(6.283185307179586*b); }

/* ext: external torque sampled at 8 kHz (n values) or NULL.
 * out: n rows x 9: i, q_enc, v_pll, ql, tau_ext(+contact), vm, aL, moving_flag, ref_acc
 * imp: peak force N, time of touch, time of peak, impulse, mean force 0.3-0.5 s after touch, hand speed at touch
 * imp is required when h is given. */
int run(const joint *p, const double *ext, const hit *h, int64_t n, uint64_t seed, float *out, double *imp)
{
  S = seed*0x9E3779B97F4A7C15ull + 0x1234567; for(int j=0;j<8;j++) u01();
  double qm=0, vm=0, ql=0, vl=0, i=0, z[3]={0,0,0}, qr=0, vr=0, ar=0, q0=0, q1=0, T=0, t0=0, hold=0.2;
  double pq=0, pv=0, wp=2*M_PI*p->pll_hz, qc=0, vc=0, icmd=0, spring=0;
  double xb=0, vb=0, wall=0, dir=0, F=0; int hitting=0, seen=0, reacted=0; double qstop=0;
  double al=1-exp(-DT*2*M_PI*p->ibw), dt8=DT*SUB, aL=0;
  /* start at rest on the gravity load */
  q0=q1=0.5*(p->qlo+p->qhi); qm=ql=pq=q0; spring=p->grav*cos(ql+p->gphase);
  qm=ql+spring/p->k+(spring>0?p->bl/2:-p->bl/2); pq=qm; i=spring/(p->N*p->kt);
  if(imp) for(int j=0;j<8;j++) imp[j]=0;
  for(int64_t s=0;s<n;s++){
    double t=s*dt8; if(h && seen && t>imp[1]+0.5) break;     /* a contact run ends half a second after touch */
    /* reference: minimum-jerk moves with random target, speed, pause */
    if(t>=t0+T+hold){
      q0=q1; q1=p->qlo+u01()*(p->qhi-p->qlo); double D=fabs(q1-q0);
      double sp=(0.1+0.9*u01())*p->vmax, ac=(0.2+0.8*u01())*p->amax;
      T=fmax(1.875*D/sp, sqrt(5.7735*D/ac)); if(T<0.02)T=0.02; t0=t; hold=u01()<0.4?0:u01()*2*p->dwell;
    }
    double x=T>0?(t-t0)/T:1; if(x>1)x=1; double D=q1-q0;
    qr=q0+D*x*x*x*(10-15*x+6*x*x); vr=D/(T>0?T:1)*30*x*x*(1-x)*(1-x); ar=x<1&&T>0?D/(T*T)*60*x*(1-3*x+2*x*x):0;
    /* encoder: once-per-turn error, noise, rounding; then the drive's tracking filter */
    double m=qm*p->N, me=m+p->enc_ecc*sin(m+0.7)+p->enc_noise*gauss();
    me=p->enc_lsb*floor(me/p->enc_lsb+0.5); double qe=me/p->N;
    double er=qe-pq; pv+=wp*wp*er*dt8; pq+=(pv+2*wp*er)*dt8; qc=qe; vc=pv;
    /* position control */
    double tq;
    int react = h && h->react && seen && t>=imp[1]+h->delay;
    if(react && !reacted){ reacted=1; qstop=qm - (h->react==3? dir*h->retreat:0); }
    if(!react) tq=p->kp*(qr-qc)+p->kd*(vr-vc)+p->Jhat*ar+p->Ghat*cos(qc+p->gphase)+p->ffc*tanh(vr/(0.02*p->vmax));
    else if(h->react==1) tq=0;
    else tq=p->kp*(qstop-qc)-p->kd*vc+p->Ghat*cos(qc+p->gphase);
    icmd=tq/(p->N*p->kt); if(icmd>p->imax)icmd=p->imax; if(icmd<-p->imax)icmd=-p->imax;
    double ta=ext?ext[s]:0;
    if(out){ float *o=out+9*s; o[0]=i;o[1]=qe;o[2]=vc;o[3]=ql;o[4]=ta-dir*F*p->lever;o[5]=vm;o[6]=aL;o[7]=fabs(vr)>0.1*p->vmax;o[8]=ar; }
    for(int j=0;j<SUB;j++){
      i+=al*(icmd-i);
      double df=qm-ql, dd=df>p->bl/2?df-p->bl/2:(df<-p->bl/2?df+p->bl/2:0);
      spring=p->k*dd+(dd!=0?p->d*(vm-vl):0);
      double mang=qm*p->N, sg=vm>0?1:-1, dq=vm*DT, Z=0;
      for(int c=0;c<3;c++) if(p->wt[c]>0){ double a=exp(-fabs(dq)/p->del[c]); z[c]=sg+(z[c]-sg)*a; Z+=p->wt[c]*z[c]; }
      double lvl=(p->Fc+p->g*fabs(spring))*(1+p->asym*sg)+p->Fs*exp(-(vm/p->vs)*(vm/p->vs));
      lvl*=1+p->rm*sin(mang+p->rphase)+0.5*p->rm*sin(p->mo*qm+p->mphase);
      double fr=Z*lvl+p->B*vm+p->Bn*sg*pow(fabs(vm),p->pn)+p->tr*sin(p->mo*qm+p->rphase);
      F=0;
      if(h && h->body_k>0){
        double tt=t+j*DT;
        if(!hitting && tt>=h->t_wall && fabs(vl)>=h->min_speed && fabs(vl)<=h->max_speed){ hitting=1; dir=vl>0?1:-1; wall=ql+dir*h->gap; xb=0; vb=0; }
        if(hitting){ double pen=dir*(ql-wall)*p->lever-xb;
          if(pen>0){ F=h->body_k*pen+h->body_c*(dir*vl*p->lever-vb); if(F<0)F=0; if(!seen){seen=1; imp[1]=tt; imp[5]=fabs(vl)*p->lever; } }
          if(h->body_m>0){ vb+=F/h->body_m*DT; xb+=vb*DT; }
          if(F>imp[0]){imp[0]=F;imp[2]=tt;} imp[3]+=F*DT;
          if(seen && tt>imp[1]+0.3 && tt<imp[1]+0.5) imp[4]+=F*DT/0.2; } }
      double am=(p->N*p->kt*i-fr-spring)/p->Jr;
      aL=(spring-p->grav*cos(ql+p->gphase)+ta-dir*F*p->lever)/p->JL;
      vm+=am*DT; vl+=aL*DT; qm+=vm*DT; ql+=vl*DT;
      if(!isfinite(qm)) return 1;
    }
  }
  return 0;
}

/* Dahl friction memory, for the detector side. Exact per position step. */
void dahl(const double *q, int64_t n, double delta, double *z)
{
  double s=0; z[0]=0;
  for(int64_t k=1;k<n;k++){ double d=q[k]-q[k-1]; if(d!=0){ double g=d>0?1:-1; s=g+(s-g)*exp(-fabs(d)/delta); } z[k]=s; }
}
