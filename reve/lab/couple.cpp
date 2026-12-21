// Run a serial chronology with the C control interface and a separate plant.
// Only the explicitly marked perfect-input comparison bypasses e_track.
#include "../controller/cycle.h"
#include "rotation.hpp"
#include <cstring>
#include <vector>

namespace bench {
using namespace rotation;
using rotation::Winding;
using rotation::Interval;
constexpr int N=75;
constexpr int used=50;
struct Settings {
    double winding_R,Lq,Ld,pairs,V,dead,drop,skew,lead,one,two;
    double rail,white,gain0,gain1,gain2,b0,b1,b2;
    double current_limit,cal_R,cal_L,cal_K,crossover,vmin,vmax;
    double alpha,algorithm,filter_mode,carriers,observer,perfect,refine;
    double dh[8];
};
// Keep a copy of each input word until consumed. Raw fields appear before
// changes of handedness. ARRIVAL and ACTION never alias waveform memory.
struct Record {
    double stamp,command,bus,reported_position,reported_speed,residual;
    double read_q,read_u,kcl,act_vq,act_vu,limited;
    double q,u,peak,torque,instant,net_W,dissipated_W,field_W,shaft_W,balance;
    double rms_sum,truth_emf_q,truth_emf_u;
    double avg_a,avg_b,avg_c,rail_a,rail_b,rail_c;
    double width_a,width_b,width_c;
    double accepted,clip;
    double counts[5][3];
};
struct Sample {int adc[3];};
struct Aperture {
    Sample block[3][N]{};
    int frozen[3]{};
    int method=0,when=0;
    void read(unsigned k,int n,Converter &m,const Phases &analog,const Phases &) {
        Sample &u=block[k%3][n];
        for(int h=0;h<3;h++) {
            int code=m.code(analog[h],h);
            if(int(k)>=when) {
                if(method==1 || (method==2 && h==0))code=0;
                if(method==3 || (method==4 && h==0))code=frozen[h];
                if(method==5)code/=2;
                if(method==6 && h==0)code=m.rail-1;
            }
            u.adc[h]=frozen[h]=code;
        }
    }
    void prepare(unsigned k,const ECalibration &c,EIntegral &a) const {
        e_begin(&a);
        int tmp[3]={};
        for(int j=used;j<N;j++)e_measure(&a,&c,k<2?tmp:block[(k-2)%3][j].adc);
        for(int j=0;j<used;j++)e_measure(&a,&c,k<1?tmp:block[(k-1)%3][j].adc);
    }
};
struct Result {
    double fault,at,peak,conservation,first_wrong,first_high,limit_count;
};

inline ECycle create(const Settings &w,const ETracker &g) {
    ECycle c{};
    c.drive.mode=15;
    c.drive.carriers=unsigned(w.carriers);
    need(c.drive.carriers>0 && c.drive.carriers<=5,"carriers");
    c.drive.half=4200/c.drive.carriers;
    c.drive.guard=(c.drive.half*8+99)/100;
    c.drive.kp=float(2.*std::numbers::pi*w.crossover*w.cal_L);
    c.drive.ki=float(2.*std::numbers::pi*w.crossover*w.cal_R*tick);
    c.drive.back=float(w.cal_K/(1.5*g.pairs*tick));
    c.drive.inductive=float(w.cal_L/tick);
    c.drive.ceiling=float(w.current_limit);
    c.drive.span=float(std::min(499.,1.4*w.rail));
    c.drive.bus_min=float(w.vmin);
    c.drive.bus_max=float(w.vmax);
    c.field.alpha=float(w.alpha);
    c.field.ohms=float(w.cal_R);
    c.field.mode=unsigned(w.algorithm);
    for(int h=0;h<4;++h)c.field.c[h]=e_xy(float(w.dh[h*2]),float(w.dh[2*h+1]));
    c.tracker=g;
    c.cal.count=N;
    c.cal.rail=w.filter_mode==0?32768:2048;
    for(int h=0;h<3;h++)c.cal.amperes[h]=float(w.rail/c.cal.rail);
    c.back=.5f+(w.filter_mode>1?float(.35e-6/tick):0.f);
    c.age=c.back+1.f/3.f;
    need(e_cycle_legal(&c),"invalid settings");
    return c;
}

inline Electronics physical(const Settings &w,std::uint64_t seed,const ECycle &ctrl) {
    Converter a;
    a.rail=ctrl.cal.rail;a.white=w.white;a.state=seed;
    a.full=w.rail;a.gain={w.gain0,w.gain1,w.gain2};a.bias={w.b0,w.b1,w.b2};
    need(w.winding_R>0 && w.Lq>0 && w.Ld>0 && std::abs(w.pairs)<=64 &&
         w.dead>=0 && w.drop>=0 && w.refine>=1 && w.refine<=64,"physical limits");
    field::Filter amp{w.lead,w.one,w.two};
    if(w.filter_mode>1)amp.check();else amp={};
    return {w.V,w.dead,w.drop,w.skew,int(w.carriers),N,int(w.refine),amp,a,
            Winding{w.winding_R,w.Lq,w.Ld,int(w.pairs)}};
}

template<class Control>
Result simulate(const Settings &w,const ETracker &g,const EAngleArrival *encoder,
           const Point *truth,const double *ideal,const double *commands,int count,int prep,
           unsigned clock,std::uint64_t seed,int fault,int begin,Record *traces,Control run) {
    ECycle c=create(w,g);
    Electronics motor=physical(w,seed,c);
    Aperture front;
    front.method=fault;front.when=begin;
    ECycleState state{};
    Result res{0.,-1.,0.,0.,-1.,-1.,0.};
    for(int i=0;i<prep;i++) {
        EEstimate ignored;
        unsigned why=e_track(&g,&state.shaft,&encoder[i],clock+50u*i,c.back,&ignored);
        if(why && why!=ET_WARM && !w.perfect) {
            res.fault=why<<8;res.at=i-prep;return res;
        }
    }
    for(int i=0;i<count;++i) {
        EIntegral current;
        front.prepare(i,c.cal,current);
        const double *cmd=commands+4*i;
        unsigned time=clock+50u*(i+prep);
        ECycleInput input{time,unsigned(i)+1u,unsigned(cmd[3]),float(cmd[0]),float(cmd[1]),
            &current,&encoder[i+prep]};
        ECycleOutput y{};
        unsigned issue=0;
        if(w.perfect) {
            y.estimate.axis=e_unit(float(ideal[2*i]));
            y.estimate.turn=float(ideal[2*i+1]);
            y.estimate.shaft=0.f;
            issue=e_feedback(&c,&state,&input,&y.estimate,&y);
        } else issue=run(&c,&state,&input,&y);
        Record &t=traces[i];
        t={};t.stamp=i*tick;t.command=cmd[0];t.bus=cmd[2];
        if(issue) {
            need(!y.action.valid,"failed output");res.fault=issue;res.at=i;return res;
        }
        need(y.action.valid==c.drive.carriers,"controller output");
        t.reported_position=std::atan2(y.estimate.axis.y,y.estimate.axis.x);
        t.reported_speed=y.estimate.turn/(tick*g.pairs);
        t.residual=y.estimate.residual;
        t.read_q=y.frame.current.x;t.read_u=y.frame.current.y;t.kcl=y.kcl;
        t.act_vq=y.action.volts.x;t.act_vu=y.action.volts.y;
        t.limited=y.action.limited;
        t.accepted=1.;
        t.clip=current.clip;
        auto acquire=[&](int n,Converter &adc,const Phases &amp,const Phases &pole) {
            front.read(i,n,adc,amp,pole);
        };
        motor.vdc=cmd[2];
        auto piece=motor.block(truth+lattice*i,y.action.width,c.drive.half,acquire);
        double norm=1./tick;
        t.q=piece.average.real()*norm;
        t.u=piece.average.imag()*norm*(w.pairs<0?-1.:1.);
        t.peak=piece.peak_A;
        t.torque=piece.Nm_s*norm;
        t.instant=piece.peak_Nm;
        t.net_W=piece.net*norm;
        t.dissipated_W=piece.dissipation*norm;
        t.field_W=piece.storage*norm;
        t.shaft_W=piece.shaft*norm;
        t.balance=piece.residual();
        t.rms_sum=piece.square_sum*norm;
        t.truth_emf_q=piece.flux.real()*norm;
        t.truth_emf_u=piece.flux.imag()*norm*(w.pairs<0?-1.:1.);
        double v[3]{};
        for(unsigned j=0;j<c.drive.carriers;j++)
            for(int leg=0;leg<3;leg++) {
                t.counts[j][leg]=y.action.width[j][leg];
                v[leg]+=double(y.action.width[j][leg])/4200.;
            }
        t.width_a=v[0];t.width_b=v[1];t.width_c=v[2];
        t.avg_a=current.sum[0]*double(c.cal.amperes[0])/N;
        t.avg_b=current.sum[1]*double(c.cal.amperes[1])/N;
        t.avg_c=current.sum[2]*double(c.cal.amperes[2])/N;
        t.rail_a=cmd[1]*v[0];t.rail_b=cmd[1]*v[1];t.rail_c=cmd[1]*v[2];
        need(std::isfinite(t.torque) && t.peak<10000. && std::isfinite(t.balance),"divergence");
        res.peak=std::max(res.peak,t.peak);
        res.conservation=std::max(res.conservation,std::abs(t.balance));
        if(t.torque*cmd[0]<0. && res.first_wrong<0.)res.first_wrong=i;
        if(t.peak>c.drive.ceiling && res.first_high<0.)res.first_high=i;
        res.limit_count+=t.limited;
    }
    return res;
}
}
template<class Control>
static int with_driver(const double *model,int cols,const ETracker *g,const EAngleArrival *arrival,
              const double *truth,const double *ideal,const double *requests,int n,int prep,
              unsigned clock,std::uint64_t seed,int fault,int begin,double *r,int nr,double *trace,int width,
              Control run) {
    using namespace bench;
    if(cols!=int(sizeof(Settings)/sizeof(double)) || nr!=int(sizeof(Result)/sizeof(double)) ||
       width!=int(sizeof(Record)/sizeof(double)) || prep<20 || n<=0 || n>30000)return -2;
    Settings w;
    std::memcpy(&w,model,sizeof(w));
    for(int i=0;i<cols;i++)if(!std::isfinite(model[i]) || std::abs(model[i])>1.e6)return -3;
    static_assert(sizeof(Point)==sizeof(double)*5 && sizeof(EAngleArrival)==32);
    try {
        // Allocation and copies keep C++ object lifetimes separate from NumPy.
        std::vector<Point> profile(n*lattice+3);
        std::memcpy(profile.data(),truth,sizeof(Point)*profile.size());
        std::vector<Record> data(n);
        auto response=simulate(w,*g,arrival,profile.data(),ideal,requests,n,prep,
                           clock,seed,fault,begin,data.data(),run);
        std::memcpy(r,&response,sizeof(response));
        std::memcpy(trace,data.data(),sizeof(Record)*data.size());
    } catch(const std::exception &){return -1;}
    return 0;
}
extern "C" int rotate(const double *model,int cols,const ETracker *g,const EAngleArrival *arrival,
              const double *truth,const double *ideal,const double *requests,int n,int prep,
              unsigned clock,std::uint64_t seed,int fault,int begin,double *r,int nr,double *trace,int width) {
    return with_driver(model,cols,g,arrival,truth,ideal,requests,n,prep,clock,seed,fault,begin,
                       r,nr,trace,width,e_cycle);
}
