/* Planar rigid-body robot whose joints are bought drives fed by a late, uneven host.
 *
 * mode 0  grasp: L limbs rooted in the world, tips clamped to one rigid object (closed chain).
 * mode 1  legs:  L limbs rooted on a floating trunk, tips on the ground (one-sided contact).
 *
 * Every joint: motor inertia (reflected) - dry friction - gear play - gear spring - link.
 * Every drive: position/velocity/torque command, stiffness and damping closed locally at 20 kHz,
 * first-order current lag. The host closes nothing, or the same law, or a trunk controller.
 * Links use absolute angles: M_ab = A_ab cos(a-b), bias A_ab sin(a-b) w_b^2.
 * Units SI. All output is OUR SIMULATION. gcc -O2 -shared -fPIC -o robot.so robot.c -lm
 */
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define ML 8
#define MN 6
#define MT 6001
#define QN 64 /* pending commands per joint; NaN handling of the apply table needs math without -ffast-math */
typedef struct {
  double mode, L, n, dt, T_end;
  /* robot */
  double link[MN], mass[MN], jr[MN], g, body_m, body_i, body_r; /* body_r: object radius / hip offset */
  double kg, dg, backlash, fric0, fric1, enc, zero_err;         /* zero_err rad, alternating sign */
  double kc, dc, kr, mu;                                        /* contact */
  /* drive */
  double kp, kd, bw_hz, extrap;       /* extrap: advance position at commanded velocity (moteus) */
  /* host */
  double closed;                      /* 0 drive closes stiffness, 1 host closes it, 2 (legs) hybrid */
  double rate, delay, skew, pattern, jitter, drop, lead; /* lead 1: target for each joint's own mean apply time; 2: also centre held values */
  double seed;
  /* task */
  double amp, freq, squeeze, rot;     /* grasp motion */
  double height, drop_h, step_h, push_n, push_t0, push_dt, kp_b, kd_b;
  /* faults */
  double fault, f_t0, f_t1, f_limb, timeout, policy; /* 1 host pause, 2 one limb loses its bus, 3 limb unpowered, 4 like 2 but everyone stops */
  double react;                       /* s from fault to the rest of the robot stopping (fault 4) */
  double rec_dt;
  double loop_hz, sq_add, sq_t;        /* drive loop rate; extra squeeze from sq_t */
} P;
typedef struct { double q, qd, ff, kp, kd, t; int k; } Cmd;

static double qr[MT][ML][MN], vr[MT][ML][MN], fr[MT][ML][MN]; /* plan table */
static const double PDT = 1e-3;
static unsigned long long rs;
static double rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return (double)(rs>>11)/9007199254740992.0; }

static int chol(int n, double *A){ for(int j=0;j<n;j++){ double s=A[j*MN+j]; for(int k=0;k<j;k++) s-=A[j*MN+k]*A[j*MN+k];
    if(s<=0) return 0; s=sqrt(s); A[j*MN+j]=s;
    for(int i=j+1;i<n;i++){ double t=A[i*MN+j]; for(int k=0;k<j;k++) t-=A[i*MN+k]*A[j*MN+k]; A[i*MN+j]=t/s; } } return 1; }
static void cs(int n,const double*A,double*b){ for(int i=0;i<n;i++){ double s=b[i]; for(int k=0;k<i;k++) s-=A[i*MN+k]*b[k]; b[i]=s/A[i*MN+i]; }
  for(int i=n-1;i>=0;i--){ double s=b[i]; for(int k=i+1;k<n;k++) s-=A[k*MN+i]*b[k]; b[i]=s/A[i*MN+i]; } }
static void solve3(double A[3][4]){ for(int i=0;i<3;i++){ int p=i; for(int r=i+1;r<3;r++) if(fabs(A[r][i])>fabs(A[p][i])) p=r;
    for(int c=0;c<4;c++){ double t=A[i][c]; A[i][c]=A[p][c]; A[p][c]=t; }
    for(int r=0;r<3;r++) if(r!=i){ double f=A[r][i]/A[i][i]; for(int c=i;c<4;c++) A[r][c]-=f*A[i][c]; } }
  for(int i=0;i<3;i++) A[i][3]/=A[i][i]; }

/* inertia pieces shared by the plant and the feedforward */
static double A_[MN][MN], B_[MN], S_;
static void pieces(const P*p){ int n=p->n; memset(A_,0,sizeof A_); memset(B_,0,sizeof B_); S_=0;
  for(int i=0;i<n;i++){ double d[MN]={0}; for(int k=0;k<i;k++) d[k]=p->link[k]; d[i]=p->link[i]/2; S_+=p->mass[i];
    for(int a=0;a<=i;a++){ B_[a]+=p->mass[i]*d[a]; for(int b=0;b<=i;b++) A_[a][b]+=p->mass[i]*d[a]*d[b]; } } }
static double li(const P*p,int i){ return p->mass[i]*p->link[i]*p->link[i]/12; }

static double root_ang(const P*p,int l){ return 2*M_PI*l/(int)p->L; }
static void objplan(const P*p,double t,double o[3],double v[3],double a[3]){ double w=2*M_PI*p->freq, A=p->amp;
  /* starts and ends at rest in position, quintic ramp of the amplitude over the first period */
  double T=1/p->freq, s=t/T, e=1,de=0,dde=0; if(s<1){ e=s*s*s*(10-15*s+6*s*s); de=30*s*s*(1-2*s+s*s)/T; dde=60*s*(1-3*s+2*s*s)/T/T; }
  double x=sin(w*t), xd=w*cos(w*t), xdd=-w*w*sin(w*t);
  double k[3]={A,A*0.5,p->rot}; for(int i=0;i<3;i++){ o[i]=k[i]*e*x; v[i]=k[i]*(de*x+e*xd); a[i]=k[i]*(dde*x+2*de*xd+e*xdd); } }

static void fk(const P*p,const double*r,const double*phi,double*pt){ pt[0]=r[0]; pt[1]=r[1]; for(int i=0;i<(int)p->n;i++){ pt[0]+=p->link[i]*cos(phi[i]); pt[1]+=p->link[i]*sin(phi[i]); } }

static double R_ROOT=0.62;
static int plan(const P*p){ int n=p->n,L=p->L, N=(int)(p->T_end/PDT)+3; if(N>MT) return 0;
  static double ph[MT][ML][MN];
  for(int l=0;l<L;l++){ double al=root_ang(p,l), r[2]={R_ROOT*cos(al),R_ROOT*sin(al)}, phi[MN];
    for(int i=0;i<n;i++) phi[i]=al+M_PI+((i%2)?-0.75:0.75)*(n>1);
    for(int t=0;t<N;t++){ double o[3],v[3],a[3]; objplan(p,t*PDT,o,v,a);
      double gx=o[0]+p->body_r*cos(al+o[2]), gy=o[1]+p->body_r*sin(al+o[2]), ga=al+M_PI+o[2];
      for(int it=0;it<(t?6:400);it++){ double pt[2]; fk(p,r,phi,pt); double e[3]={gx-pt[0],gy-pt[1],ga-phi[n-1]};
        /* minimum-norm step in joint space */
        double J[3][MN]={{0}}; for(int j=0;j<n;j++) for(int k=j;k<n;k++){ J[0][j]-=p->link[k]*sin(phi[k]); J[1][j]+=p->link[k]*cos(phi[k]); } for(int j=0;j<n;j++) J[2][j]=1;
        double G[3][4]; for(int a1=0;a1<3;a1++){ for(int b=0;b<3;b++){ G[a1][b]=(a1==b)*1e-10; for(int j=0;j<n;j++) G[a1][b]+=J[a1][j]*J[b][j]; } G[a1][3]=e[a1]; }
        solve3(G); double c=0, sc=t?1:0.3; for(int j=0;j<n;j++){ double dq=0; for(int a1=0;a1<3;a1++) dq+=J[a1][j]*G[a1][3]; c+=sc*dq; phi[j]+=c; } }
      memcpy(ph[t][l],phi,sizeof phi); for(int j=0;j<n;j++) qr[t][l][j]=phi[j]-(j?phi[j-1]:0); }
    for(int t=0;t<N;t++){ int a=t?t-1:0,b=t<N-1?t+1:N-1; double w[MN],ac[MN]; int m=t<1?1:(t>N-2?N-2:t);
      for(int j=0;j<n;j++){ vr[t][l][j]=(qr[b][l][j]-qr[a][l][j])/((b-a)*PDT); w[j]=(ph[b][l][j]-ph[a][l][j])/((b-a)*PDT); ac[j]=(ph[m+1][l][j]-2*ph[m][l][j]+ph[m-1][l][j])/PDT/PDT; }
      /* inverse dynamics, object share and squeeze */
      double o[3],v[3],ao[3]; objplan(p,t*PDT,o,v,ao); double al2=al+o[2]; const double*f=ph[t][l];
      double sq=p->squeeze+(t*PDT>=p->sq_t?p->sq_add:0), F[2]={p->body_m*ao[0]/L-sq*cos(al2), p->body_m*ao[1]/L-sq*sin(al2)};
      double Q[MN],tau=0; for(int a1=0;a1<n;a1++){ Q[a1]=li(p,a1)*ac[a1]; for(int b1=0;b1<n;b1++) Q[a1]+=A_[a1][b1]*(cos(f[a1]-f[b1])*ac[b1]+sin(f[a1]-f[b1])*w[b1]*w[b1]);
        Q[a1]+=p->link[a1]*(-sin(f[a1])*F[0]+cos(f[a1])*F[1]); }
      for(int j=n-1;j>=0;j--){ tau+=Q[j]; double qa=ac[j]-(j?ac[j-1]:0); fr[t][l][j]=tau+p->jr[j]*qa; } } }
  return 1; }
static void look(double t,int l,int j,double*q,double*v,double*f){ if(t<0)t=0; double x=t/PDT; int i=x; if(i>MT-2)i=MT-2; double s=x-i,h=PDT;
  double a=qr[i][l][j],b=qr[i+1][l][j],c=vr[i][l][j]*h,d=vr[i+1][l][j]*h;
  *q=a+s*(c+s*((3*(b-a)-2*c-d)+s*(2*(a-b)+c+d))); *v=vr[i][l][j]*(1-s)+vr[i+1][l][j]*s; *f=fr[i][l][j]*(1-s)+fr[i+1][l][j]*s; }

/* Apply times from the bus model: seconds after the host's tick for [cycle][joint], NaN = never; aim: what the host expects. */
static const double*TAB=0,*AIM=0; static int TABN=0,TABW=0;
void set_apply(const double*tab,const double*aim,int cycles,int axes){ TAB=tab; AIM=aim; TABN=cycles; TABW=axes; }

/* out rows: t, body x,y,th, then per limb fx,fy (force of tip on object / of ground on foot); returns rows, <0 on blow-up */
int run(const P*p,double*out,int maxrows,double*diag){
  int L=p->L,n=p->n,legs=p->mode>0.5; double dt=p->dt; rs=88172645463325252ULL ^ ((unsigned long long)(p->seed+1)*0x9E3779B97F4A7C15ULL); for(int i=0;i<8;i++) rnd();
  if(L>ML||n>MN) return -2; pieces(p); int cap=(int)(p->T_end/PDT)+2; if(cap>MT-1) return -3;
  double b[3]={0},bv[3]={0},phi[ML][MN],w[ML][MN]={{0}},m[ML][MN],mw[ML][MN]={{0}},tm[ML][MN]={{0}},rho[ML][2],stand[MN]={0};
  double vf[ML][MN]={{0}},qm_old[ML][MN];
  if(!legs){ if(!plan(p)) return -3; for(int l=0;l<L;l++){ double al=root_ang(p,l),s=0; rho[l][0]=p->body_r*cos(al); rho[l][1]=p->body_r*sin(al); for(int j=0;j<n;j++){ s+=qr[0][l][j]; phi[l][j]=s; } } }
  else { /* two-link leg, symmetric stance; hips spread along x in pairs */
    double h=p->height,l1=p->link[0],l2=p->link[1],c=(h*h-l1*l1-l2*l2)/(2*l1*l2),k=-acos(c); double a=atan2(-h,0)-atan2(l2*sin(k),l1+l2*cos(k)); stand[0]=a; stand[1]=k;
    int half=L/2; for(int l=0;l<L;l++){ int col=l%half; rho[l][0]=half>1?p->body_r*(2.0*col/(half-1)-1):0; rho[l][1]=0; phi[l][0]=a; phi[l][1]=a+k; }
    b[1]=h+p->drop_h; }
  double sk[ML][MN]; int id=0,NA=L*n; for(int l=0;l<L;l++) for(int j=0;j<n;j++,id++){ int pt=p->pattern;
    double u= pt==0? (l%2) : pt==1? (double)j/(n>1?n-1:1) : pt==2? (double)id/(NA-1) : rnd(); sk[l][j]=u*p->skew; m[l][j]=phi[l][j]-(j?phi[l][j-1]:0); }
  static Cmd ring[ML][MN][QN]; static int head[ML][MN],tail[ML][MN]; Cmd cur[ML][MN]; memset(head,0,sizeof head); memset(tail,0,sizeof tail);
  for(int l=0;l<L;l++) for(int j=0;j<n;j++){ double q,v,f; if(legs){q=stand[j];v=0;f=0;} else look(0,l,j,&q,&v,&f); cur[l][j]=(Cmd){q,v,f,p->closed==1?0:p->kp,p->closed==1?0:p->kd,0,0}; qm_old[l][j]=m[l][j]; }
  double qs[ML][MN],qds[ML][MN]; int latched[ML][MN]; for(int l=0;l<L;l++) for(int j=0;j<n;j++){ qs[l][j]=m[l][j]; qds[l][j]=0; latched[l][j]=-1; }
  double T=1/p->rate, delay=p->delay; if(p->closed>0&&delay<p->skew) delay=p->skew; long k=0,steps=llround(p->T_end/dt); int rows=0; long recn=llround(p->rec_dt/dt); if(recn<1)recn=1;
  int cdiv=llround(1/p->loop_hz/dt); if(cdiv<1)cdiv=1; double lag=1-exp(-2*M_PI*p->bw_hz*dt), vlp=1-exp(-2*M_PI*400/p->loop_hz); double Fc[ML][2]={{0}},contact_seen[ML]={0},footx[ML]; double tcmd[ML][MN]={{0}}; double wmax=0,taumax=0; int held[ML][MN]={{0}}; double hold[ML][MN]={{0}}, lastrx[ML][MN]={{0}};
  for(int l=0;l<L;l++) footx[l]=NAN; int computed=-1; double Ihold[3]={0}; double fsum[ML]={0};
  for(long s=0;s<steps;s++){ double t=s*dt;
    /* ---- host ---- */
    double tk=k*T;
    if(t>=tk-1e-12&&computed<k-1){ computed=k-1; }
    if(p->closed>0) for(int l=0;l<L;l++) for(int j=0;j<n;j++) if(latched[l][j]<k&&t>=tk+sk[l][j]-1e-12){ latched[l][j]=k; double q=m[l][j]; if(p->enc>0) q=floor(q/p->enc)*p->enc; qs[l][j]=q; qds[l][j]=p->enc>0?vf[l][j]:mw[l][j]; }
    if(t>=tk+(p->closed>0?p->skew:0)-1e-12){ int pause=(p->fault==1&&tk>=p->f_t0&&tk<p->f_t1);
      double Fd[ML][2]={{0}};
      if(legs&&p->closed>0){ int nc=0; double sx=0,sxx=0; double X[ML]; for(int l=0;l<L;l++){ contact_seen[l]=fsum[l]>5; if(contact_seen[l]){ double a=b[2]+qs[l][0],c=a+qs[l][1]; X[l]=rho[l][0]*cos(b[2])+p->link[0]*cos(a)+p->link[1]*cos(c); nc++; sx+=X[l]; sxx+=X[l]*X[l]; } }
        double Mt=p->body_m+L*S_; if(nc>1){ double Fx=Mt*(-p->kp_b*b[0]-p->kd_b*bv[0]),Fy=Mt*(p->g+p->kp_b*(p->height-b[1])-p->kd_b*bv[1]),Mz=(p->body_i+Mt*0.02)*(-p->kp_b*b[2]-p->kd_b*bv[2])-0;
          /* vertical forces: least norm of f with sum f = Fy, sum x f = Mz + b_y Fx */ double mz=Mz-(b[1])*Fx*0; double D=nc*sxx-sx*sx; double lam=0,mu_=0; mz=Mz-Fx*b[1];
          if(D>2.5e-3*nc*nc){ /* feet spread under 5 cm rms cannot make a pitch moment; dividing by that spread once asked for 10 kN */ lam=(sxx*Fy-sx*mz)/D; mu_=(nc*mz-sx*Fy)/D; } else lam=Fy/nc;
          for(int l=0;l<L;l++) if(contact_seen[l]){ double fy=lam+mu_*X[l]; if(fy<0)fy=0; if(fy>3*Mt*p->g)fy=3*Mt*p->g; double fx=Fx/nc,lim=p->mu*fy; if(fx>lim)fx=lim; if(fx<-lim)fx=-lim; Fd[l][0]=fx; Fd[l][1]=fy; } } }
      for(int l=0;l<L;l++) for(int j=0;j<n;j++){ double ta=tk+delay+sk[l][j]+rnd()*p->jitter; int lost=rnd()<p->drop; double aim=delay+sk[l][j]+p->jitter/2; if(TAB){ double x=TAB[(k%TABN)*TABW+l*n+j]; if(isnan(x)) lost=1; ta=tk+x; aim=AIM[l*n+j]; } if(pause||lost) continue;
        if((p->fault==2||p->fault==4)&&l==(int)p->f_limb&&tk>=p->f_t0) continue;
        double q,v,f; double te=tk+(p->lead>0.5?aim:0);
        if(legs){ q=stand[j]; v=0; f=0; if(p->closed>0&&contact_seen[l]){ double a=b[2]+qs[l][0],c=a+qs[l][1]; double J2x=-p->link[1]*sin(c),J2y=p->link[1]*cos(c),J1x=J2x-p->link[0]*sin(a),J1y=J2y+p->link[0]*cos(a); f=-(j==0?J1x*Fd[l][0]+J1y*Fd[l][1]:J2x*Fd[l][0]+J2y*Fd[l][1]); } }
        else { look(te,l,j,&q,&v,&f);
          if(p->lead>1.5){ double q1; look(te+0.5*T,l,j,&q1,&v,&f); if(p->extrap<0.5) q=q1; } /* aim held values at the middle of the time they will be held */
          if(p->fault==1&&p->react>0&&tk>=p->f_t1){ /* the host restarts the plan from where the drives stopped, over react seconds */
            double x=te-p->f_t1,tb=p->react,u=x<tb?x*x/(2*tb):x-tb/2,vs=x<tb?x/tb:1,q2,v2,f2; look(p->f_t0+p->timeout+u,l,j,&q2,&v2,&f2); q=q2; v=v2*vs; f=f2*vs; }
          if(p->fault==4&&te>p->f_t0+p->react){ double x=te-p->f_t0-p->react,tb=0.1,u=x<tb?x-x*x/(2*tb):tb/2,vs=x<tb?1-x/tb:0; double q2,v2,f2; look(p->f_t0+p->react+u,l,j,&q2,&v2,&f2); q=q2; v=v2*vs; f=f2; } }
        Cmd c={q,v,f,p->kp,p->kd,ta,0}; if(p->closed==1){ c.ff=f+p->kp*(q-qs[l][j])+p->kd*(v-qds[l][j]); c.kp=c.kd=0; }
        int h=head[l][j]; if((h+1)%QN!=tail[l][j]){ ring[l][j][h]=c; head[l][j]=(h+1)%QN; } }
      k++; }
    /* ---- drives ---- */
    if(s%cdiv==0) for(int l=0;l<L;l++) for(int j=0;j<n;j++){
      while(tail[l][j]!=head[l][j]&&ring[l][j][tail[l][j]].t<=t+1e-12){ cur[l][j]=ring[l][j][tail[l][j]]; lastrx[l][j]=t; tail[l][j]=(tail[l][j]+1)%QN; held[l][j]=0; }
      Cmd*c=&cur[l][j]; double q=m[l][j]+p->zero_err*((l+j)%2?1:-1),v=mw[l][j]; if(p->enc>0){ q=floor(q/p->enc)*p->enc; double raw=(q-qm_old[l][j])/(cdiv*dt); qm_old[l][j]=q; vf[l][j]+=vlp*(raw-vf[l][j]); v=vf[l][j]; }
      double qc=c->q+(p->extrap>0.5?c->qd*(t-c->t):0),vc=c->qd,kp=c->kp,kd=c->kd,ff=c->ff;
      if(p->timeout>0&&t-lastrx[l][j]>p->timeout){ if(!held[l][j]){ held[l][j]=1; hold[l][j]=qc; } vc=0; if(p->policy<0.5){ kp=0; kd=p->kd; ff=0; } else { kp=p->kp; kd=p->kd; qc=hold[l][j]; } }
      if(p->fault==3&&l==(int)p->f_limb&&t>=p->f_t0) tcmd[l][j]=0; else tcmd[l][j]=ff+kp*(qc-q)+kd*(vc-v); }
    /* ---- plant ---- */
    double Rc=cos(b[2]),Rs=sin(b[2]); double BA[3][4]={{0}}; double phidd[ML][MN],Mi[ML][MN*MN],qg[ML][MN],Cx[ML][MN],Cy[ML][MN],bodyF[3]={0}; 
    if(legs){ BA[0][0]=BA[1][1]=p->body_m; BA[2][2]=p->body_i; BA[1][3]=-p->body_m*p->g; if(t>=p->push_t0&&t<p->push_t0+p->push_dt) BA[0][3]+=p->push_n; }
    for(int l=0;l<L;l++){ double c[MN],sn[MN]; for(int j=0;j<n;j++){ c[j]=cos(phi[l][j]); sn[j]=sin(phi[l][j]); }
      double Rr[2]={Rc*rho[l][0]-Rs*rho[l][1],Rs*rho[l][0]+Rc*rho[l][1]}; double r[2],rv[2]={0,0};
      if(legs){ r[0]=b[0]+Rr[0]; r[1]=b[1]+Rr[1]; rv[0]=bv[0]-bv[2]*Rr[1]; rv[1]=bv[1]+bv[2]*Rr[0]; } else { double al=root_ang(p,l); r[0]=R_ROOT*cos(al); r[1]=R_ROOT*sin(al); }
      double pt[2]={r[0],r[1]},vt[2]={rv[0],rv[1]}; for(int j=0;j<n;j++){ pt[0]+=p->link[j]*c[j]; pt[1]+=p->link[j]*sn[j]; vt[0]-=p->link[j]*sn[j]*w[l][j]; vt[1]+=p->link[j]*c[j]*w[l][j]; }
      double F[2]={0,0},Mt=0; /* on the tip */
      if(!legs){ double o[2]={b[0]+Rr[0],b[1]+Rr[1]},ov[2]={bv[0]-bv[2]*Rr[1],bv[1]+bv[2]*Rr[0]}; for(int i=0;i<2;i++) F[i]=p->kc*(o[i]-pt[i])+p->dc*(ov[i]-vt[i]);
        double al=root_ang(p,l); Mt=p->kr*(b[2]+al+M_PI-phi[l][n-1])+p->kr*2e-3*(bv[2]-w[l][n-1]); bodyF[0]-=F[0]; bodyF[1]-=F[1]; bodyF[2]-=Rr[0]*F[1]-Rr[1]*F[0]+Mt; Fc[l][0]=-F[0]; Fc[l][1]=-F[1]; }
      else { double gh=(l==0?p->step_h:0),pen=gh-pt[1]; if(pen>0){ double fn=p->kc*pen-p->dc*vt[1]; if(fn<0)fn=0; if(isnan(footx[l])) footx[l]=pt[0]; double ft=-p->kc*(pt[0]-footx[l])-p->dc*vt[0]; if(fabs(ft)>p->mu*fn){ ft=copysign(p->mu*fn,ft); footx[l]=pt[0]+(ft+p->dc*vt[0])/p->kc; } F[0]=ft; F[1]=fn; } else footx[l]=NAN; Fc[l][0]=F[0]; Fc[l][1]=F[1]; fsum[l]+= (F[1]-fsum[l])*0.05; }
      double*M=Mi[l]; for(int a=0;a<n;a++){ double h=0; for(int e=0;e<n;e++){ double cd=c[a]*c[e]+sn[a]*sn[e],sd=sn[a]*c[e]-c[a]*sn[e]; M[a*MN+e]=A_[a][e]*cd; h+=A_[a][e]*sd*w[l][e]*w[l][e]; } M[a*MN+a]+=li(p,a);
        qg[l][a]=-h-B_[a]*p->g*c[a]+p->link[a]*(-sn[a]*F[0]+c[a]*F[1]); Cx[l][a]=-B_[a]*sn[a]; Cy[l][a]=B_[a]*c[a]; }
      qg[l][n-1]+=Mt; double tau0=0;
      for(int j=0;j<n;j++){ double qj=phi[l][j]-(j?phi[l][j-1]:(legs?b[2]:0)),wj=w[l][j]-(j?w[l][j-1]:(legs?bv[2]:0)); tm[l][j]+=lag*(tcmd[l][j]-tm[l][j]);
        double d=m[l][j]-qj,hb=p->backlash/2,e=d>hb?d-hb:d<-hb?d+hb:0,tg=e!=0?p->kg*e+p->dg*(mw[l][j]-wj):0; if(tg*e<0) tg=0; if(hb==0) tg=p->kg*d+p->dg*(mw[l][j]-wj);
        double free=mw[l][j]+dt*(tm[l][j]-tg)/p->jr[j],fl=dt*(p->fric0+p->fric1*fabs(tg))/p->jr[j]; mw[l][j]=fabs(free)<=fl?0:free-copysign(fl,free); m[l][j]+=dt*mw[l][j];
        if(fabs(tg)>taumax)taumax=fabs(tg); if(fabs(wj)>wmax)wmax=fabs(wj);
        qg[l][j]+=tg; if(j) qg[l][j-1]-=tg; else tau0=tg; }
      if(!chol(n,M)) return -4;
      if(!legs){ memcpy(phidd[l],qg[l],sizeof phidd[l]); cs(n,M,phidd[l]); }
      else { double x[MN],y[MN],z[MN]; memcpy(x,Cx[l],sizeof x); memcpy(y,Cy[l],sizeof y); memcpy(z,qg[l],sizeof z); cs(n,M,x); cs(n,M,y); cs(n,M,z);
        double La[2][2]={{S_,0},{0,S_}},wr[2]={F[0],F[1]-S_*p->g}; for(int a=0;a<n;a++){ double hw=B_[a]*w[l][a]*w[l][a]; wr[0]+=hw*c[a]-Cx[l][a]*z[a]; wr[1]+=hw*sn[a]-Cy[l][a]*z[a]; La[0][0]-=Cx[l][a]*x[a]; La[0][1]-=Cx[l][a]*y[a]; La[1][0]-=Cy[l][a]*x[a]; La[1][1]-=Cy[l][a]*y[a]; }
        double E[2]={-Rr[1],Rr[0]},ce[2]={-bv[2]*bv[2]*Rr[0],-bv[2]*bv[2]*Rr[1]}; double w2[2]={wr[0]-La[0][0]*ce[0]-La[0][1]*ce[1],wr[1]-La[1][0]*ce[0]-La[1][1]*ce[1]};
        double LE[2]={La[0][0]*E[0]+La[0][1]*E[1],La[1][0]*E[0]+La[1][1]*E[1]};
        for(int i=0;i<2;i++){ for(int e=0;e<2;e++) BA[i][e]+=La[i][e]; BA[i][2]+=LE[i]; BA[2][i]+=E[0]*La[0][i]+E[1]*La[1][i]; BA[i][3]+=w2[i]; } BA[2][2]+=E[0]*LE[0]+E[1]*LE[1]; BA[2][3]+=E[0]*w2[0]+E[1]*w2[1]-tau0; } }
    double acc[3]; if(legs){ solve3(BA); for(int i=0;i<3;i++) acc[i]=BA[i][3];
      for(int l=0;l<L;l++){ double Rr[2]={Rc*rho[l][0]-Rs*rho[l][1],Rs*rho[l][0]+Rc*rho[l][1]}; double a0=acc[0]-acc[2]*Rr[1]-bv[2]*bv[2]*Rr[0],a1=acc[1]+acc[2]*Rr[0]-bv[2]*bv[2]*Rr[1]; for(int a=0;a<n;a++) phidd[l][a]=qg[l][a]-Cx[l][a]*a0-Cy[l][a]*a1; cs(n,Mi[l],phidd[l]); } }
    else { acc[0]=bodyF[0]/p->body_m; acc[1]=bodyF[1]/p->body_m-p->g; acc[2]=bodyF[2]/p->body_i; }
    if(s%recn==0&&rows<maxrows){ double*o=out+rows*(4+2*ML); o[0]=t; for(int i=0;i<3;i++) o[1+i]=b[i]; for(int l=0;l<ML;l++){ o[4+2*l]=l<L?Fc[l][0]:0; o[5+2*l]=l<L?Fc[l][1]:0; } rows++; }
    for(int i=0;i<3;i++){ bv[i]+=dt*acc[i]; b[i]+=dt*bv[i]; } for(int l=0;l<L;l++) for(int j=0;j<n;j++){ w[l][j]+=dt*phidd[l][j]; phi[l][j]+=dt*w[l][j]; if(!(fabs(w[l][j])<500)) { if(diag){diag[0]=wmax;diag[1]=taumax;diag[2]=t;} return -1; } } 
  }
  /* kinetic+potential energy for the free-motion test */
  double E=0.5*p->body_m*(bv[0]*bv[0]+bv[1]*bv[1])+0.5*p->body_i*bv[2]*bv[2]+p->body_m*p->g*b[1];
  for(int l=0;l<L;l++){ double r[2],v[2]={0,0}; if(legs){ r[1]=b[1]+sin(b[2])*rho[l][0]; v[0]=bv[0]-bv[2]*sin(b[2])*rho[l][0]; v[1]=bv[1]+bv[2]*cos(b[2])*rho[l][0]; } else r[1]=R_ROOT*sin(root_ang(p,l));
    for(int j=0;j<n;j++){ double c=cos(phi[l][j]),q=sin(phi[l][j]),h=p->link[j]/2,vx=v[0]-h*q*w[l][j],vy=v[1]+h*c*w[l][j]; E+=0.5*p->mass[j]*(vx*vx+vy*vy)+0.5*li(p,j)*w[l][j]*w[l][j]+p->mass[j]*p->g*(r[1]+h*q); v[0]-=2*h*q*w[l][j]; v[1]+=2*h*c*w[l][j]; r[1]+=2*h*q; E+=0.5*p->jr[j]*mw[l][j]*mw[l][j]; double qj=phi[l][j]-(j?phi[l][j-1]:(legs?b[2]:0)); double d=m[l][j]-qj; E+=0.5*p->kg*d*d; } }
  if(diag){ diag[0]=wmax; diag[1]=taumax; diag[2]=p->T_end; diag[3]=E; }
  return rows; }
