// Laboratory excitation harness. Only this file may add perturbing counts.
#include "terminal.cpp"
#include "../controller/regulate.h"

namespace signalbench {
using namespace detail;
struct Stimulus {
    ERegulator regulator{};
    unsigned location=0;
    double q=0.,u=0.;
    double actual_q=0.,actual_u=0.,limited=0.;
    unsigned operator()(const ECycle *p,ECycleState *h,const ECycleInput *in,ECycleOutput *y,
                        const EMotion *o,EForecastState *s,const EForecast *f,
                        EMotionEvent *r,const EAlignment *boot,const EHeading *t) {
        unsigned status=e_regulate(p,h,in,y,o,s,f,r,boot,t,&regulator);
        if(status || (!q && !u))return status;
        // Nominal voltage vector plus a rotating differential component.
        // Do not change the common mode. Record how much was injected.
        need(location==1u || location==2u,"injection location");
        EAction &a=y->action;
        EFrame &m=y->frame;
        for(unsigned j=0;j<3;j++) {
            double step=m.age+(j+.5)/3.;
            C unit=C(m.axis.x,m.axis.y)*std::polar(1.,m.turn*step);
            C target=unit*C(q,u);
            if(p->tracker.phase_sign<0)target=std::conj(target);
            Phases delta=phase(target);
            for(int k=0;k<3;k++) {
                int old=int(a.width[j][k]);
                int desired=old+int(std::round(1400.*delta[k]/m.bus));
                int applied=std::clamp(desired,112,1288);
                if(applied!=desired)limited++;
                a.width[j][k]=unsigned(applied);
                delta[k]=(applied-old)*(m.bus/1400.);
            }
            C change=space(delta);
            if(p->tracker.phase_sign<0)change=std::conj(change);
            C back=change*std::conj(unit);
            actual_q+=back.real()/3.;
            actual_u+=back.imag()/3.;
            if(location==1u)s->observer.past[j]=e_add(s->observer.past[j],
                                  e_xy(float(change.real()),float(change.imag())));
        }
        return 0;
    }
};

struct Probe {
    double q,u,limiting,end_q,end_u;
};

static int trace_loop(const Choice &guide,const Settings &w,const ETracker &g,const Configuration &q,
      const EAngleArrival *arrival,const double *truth,const double *requests,unsigned clock,
      std::uint64_t seed,int failure,int start,int n,int prep,double *r,double *trace,
      double *detail_log,const double *setting,const double *drive,double *diag) {
    Runner runner(guide,w,g,q,seed,failure,start);
    for(int i=0;i<prep;i++) {
        EEstimate ignored;
        unsigned why=e_track(&g,&runner.memory.shaft,&arrival[i],clock+50u*i,runner.local.back,&ignored);
        if(why && why!=ET_WARM) {
            runner.totals.fault=why<<8;runner.totals.at=i-prep;break;
        }
    }
    need(setting[3]>=0. && setting[3]<=2. && setting[4]>=0. && setting[4]<=2.,"stimulus");
    ERegulator regulator{float(setting[0]),float(setting[1]),float(setting[2]),unsigned(setting[3])};
    for(int i=0;i<n && !runner.totals.fault;i++) {
        Point curve[lattice+3];
        std::memcpy(curve,truth+5*lattice*i,sizeof(curve));
        Record result{};
        Feedback log{};
        Stimulus test{regulator,unsigned(setting[4]),drive[i*2],drive[i*2+1]};
        auto call=[&test](auto... x){return test(x...);};
        runner.row(unsigned(i),arrival+prep+i,curve,requests+i*4,clock+50u*(i+prep),result,log,call);
        C mean=runner.bridge.winding.state;
        Probe probe{test.actual_q,test.actual_u,test.limited,mean.real(),
                       mean.imag()*(runner.bridge.winding.pair<0?-1.:1.)};
        std::memcpy(trace+sizeof(Record)/sizeof(double)*i,&result,sizeof(result));
        std::memcpy(detail_log+sizeof(Feedback)/sizeof(double)*i,&log,sizeof(log));
        std::memcpy(diag+5*i,&probe,sizeof(probe));
    }
    std::memcpy(r,&runner.totals,sizeof(runner.totals));
    return 0;
}
}

extern "C" int tuned(const double *model,int cols,const ETracker *g,const EAngleArrival *arrival,
              const double *truth,const double *,const double *requests,int n,int prep,
              unsigned clock,std::uint64_t seed,int failure,int start,double *r,int nr,double *trace,int width,
              const double *choice,int fields,const double *driver,int variables,double *detail_log,int stride,
              const double *setting,const double *drive,double *diag,int len) {
    using namespace signalbench;
    if(cols!=int(sizeof(Settings)/sizeof(double)) || nr!=int(sizeof(bench::Result)/sizeof(double)) ||
       width!=int(sizeof(Record)/sizeof(double)) || variables!=int(sizeof(Configuration)/sizeof(double)) ||
       stride!=int(sizeof(Feedback)/sizeof(double)) || prep<20 || n<=0 || n>30000 ||
       fields<19 || fields>E_LOOK+19 || len!=5)return -2;
    for(int k=0;k<cols;k++)if(!std::isfinite(model[k]) || std::abs(model[k])>1.e6)return -3;
    for(int k=0;k<fields;k++)if(!std::isfinite(choice[k]) || std::abs(choice[k])>5.e9)return -4;
    for(int k=0;k<variables;k++)if(!std::isfinite(driver[k]) || std::abs(driver[k])>1.e7)return -5;
    for(int k=0;k<2*n;k++)if(!std::isfinite(drive[k]) || std::abs(drive[k])>50.)return -6;
    Configuration q{};
    Settings w{};
    std::memcpy(&q,driver,sizeof(q));std::memcpy(&w,model,sizeof(w));
    Choice plan;
    if(!plan.prepare(choice,fields,q))return -7;
    try {
        return trace_loop(plan,w,*g,q,arrival,truth,requests,clock,seed,failure,start,
                          n,prep,r,trace,detail_log,setting,drive,diag);
    } catch(const std::exception &){return -1;}
}
