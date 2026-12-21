// One bounded 20 kHz update with three causally separate 60 kHz events.
// Nothing in the controller takes a Pole, Point, Crossing or true winding.
#include "orient.cpp"
#include "../controller/commutation.h"
#include "terminal.hpp"

namespace detail {
using namespace terminal;
using bench::Record;
using bench::Settings;

struct Configuration {
    double capacitor,curve,clamp,propagation,gap,slew,skew,interval,subdivide,ti,tj,tk;
    double phase,step,offset,noise,missing,invalid,miss_at; // counter in eighths
    double mode,see,dead,diode,feedback;
    double charge,edge,drop,arrival,shape;
};
struct Feedback {
    double estimate,model,peak,raw,rate,shift,deviation,trim;
    // summed squared timing error in ns^2, then peak timing error
    double observed,wanted,delivered,top_ms,top_cmd,top_applied;
    double measured_ns,requested_ns,applied_ns,multiple,clipped,correction,events;
    double actual[3][3],observed_time[3][3],sent[3][3],rise[3][3],fall[3][3];
};

struct Choice {
    EMotion motion{};
    EForecast prediction{};
    EAlignment init{};
    EHeading heading{};
    ETiming time{};
    ETransition model{};
    bool prepare(const double *d,int count,const Configuration &q) {
        if(count<19 || count>19+E_LOOK || !(d[9]>=0. && d[9]<=3.))return false;
        const auto f=[](double v){return float(v);};
        motion={f(d[0]),f(d[1]),f(d[2]),f(d[3]),f(d[4]),f(d[5]),f(d[6]),f(d[7]),f(d[8]),
                unsigned(d[9]),f(d[10])};
        prediction.count=unsigned(count-19);
        for(unsigned k=0;k<prediction.count;k++)prediction.tap[k]=f(d[11+k]);
        const double *b=d+count-8;
        if(!(b[0]>=0. && b[0]<=1. && b[1]>=0. && b[1]<4294967296.))return false;
        init={unsigned(b[0]),unsigned(b[1]),f(b[2]),f(b[3]),f(b[4])};
        heading={f(b[5]),f(b[6]),f(b[7])};
        if(q.mode<0 || q.see<0)return false;
        time={unsigned(q.mode),unsigned(q.see),int(q.dead),int(q.diode),int(q.feedback)};
        if(q.shape<0. || q.shape>2.)return false;
        model={f(q.charge),f(q.edge),f(q.drop),f(q.arrival),unsigned(q.shape)};
        return e_motion_valid(&motion) && e_transition_ok(&model) &&
                (!prediction.count || e_forecast_ok(&prediction)) &&
                e_accept_timing(&time);
    }
};

struct Sensor {
    Converter noise;
    const Configuration &q;
    int stamp(double sec,bool down) {
        double offset=(down?.5:-.5)*q.offset+q.noise*noise.noise();
        double value=sec*8./timer+offset;
        return int(std::round(q.phase+q.step*std::round((value-q.phase)/q.step)));
    }
    EEdges sample_point(const Crossings &v,int index) {
        EEdges r{stamp(v.up,false),stamp(v.down,true),v.changes};
        if(index==int(q.miss_at)) {
            if(q.missing)r.seen=1;
            if(q.invalid)r.fall=r.rise;
        }
        return r;
    }
};

struct Runner {
    const Choice *guide;
    ECycle local;
    ECycleState memory{};
    EForecastState view{};
    EError errors[3]{};
    ETerminal recent[6]{};
    bench::Aperture front{};
    Three bridge;
    Sensor probe;
    bench::Result totals{0.,-1.,0.,0.,-1.,-1.,0.};

    unsigned fault(unsigned step,unsigned code) {
        totals.at=step;totals.fault=code;
        EAction a{};
        return e_latch(&memory.work.control,&a,code);
    }

    Runner(const Choice &plan,const Settings &base,const ETracker &g,const Configuration &q,
           std::uint64_t seed,int failure,int start):
        guide(&plan),local(bench::create(base,g)),bridge{},
        probe{Converter{},q} {
        auto initial=bench::physical(base,seed,local);
        Driver physical{q.capacitor,q.curve,q.clamp,q.propagation,q.gap,q.slew,
                    q.skew,q.interval,int(q.subdivide),{q.ti,q.tj,q.tk}};
        physical.check();
        need(q.phase>=0. && q.phase<=q.step && q.step>=.05 && q.step<=80 &&
              q.noise>=0. && q.noise<=100. && std::abs(q.offset)<100.,"digitizer");
        need(base.carriers==3 && base.perfect==0. && initial.gap==0.,"closed-loop only");
        bridge={physical,initial.motor,initial.amp,initial.adc,initial.vdc};
        probe.noise.state=seed^0x5367ac19fa8e109bULL;
        front.method=failure;front.when=start;
    }

    // Exchange the control algorithm without changing the motor or reading
    // its hidden state. The callback gets the same measurements as e_orient.
    template<class Update=decltype(&e_orient)>
    unsigned row(unsigned i,const EAngleArrival *arrival,const Point *ref,
                 const double *cmd,unsigned clock,Record &t,Feedback &log,Update update=e_orient) {
        const ETiming &tuning=guide->time;
        EIntegral current;
        front.prepare(i,local.cal,current);
        ECycleInput input{clock,i+1u,unsigned(cmd[3]),float(cmd[0]),float(cmd[1]),
            &current,arrival};
        ECycleOutput control{};
        EMotionEvent a{};
        unsigned why=0;
        if(i>=2u && (tuning.sense || tuning.strategy==EC_BLOCK)) {
            ETerminal seen[3];
            for(unsigned j=0;j<3;j++)seen[j]=recent[(3*i-4+j)%6];
            if(tuning.sense)why=e_replace(&local,&view.observer,seen);
            if(why)return fault(i,why);
            if(tuning.strategy==EC_BLOCK) {
                for(int h=0;h<3;h++) {
                    why=e_update(&tuning,&errors[h],seen[2].phase[h].error);
                    if(why)return fault(i,why);
                }
            }
        }
        why=update(&local,&memory,&input,&control,&guide->motion,&view,
                  guide->prediction.count?&guide->prediction:nullptr,&a,&guide->init,&guide->heading);
        t={};t.stamp=i*tick;t.command=cmd[0];t.bus=cmd[2];
        if(why) {
            need(!control.action.valid,"continued on fault");
            return fault(i,why);
        }
        const EAction &pulse=control.action;
        need(pulse.valid==3,"expected three pulses");
        log.estimate=a.estimated_V.x;log.model=a.estimated_V.y;
        log.peak=a.previous_error;log.raw=a.encoder;log.rate=a.angular;
        log.shift=a.projection;log.deviation=a.skew;log.trim=a.trimmed;
        t.reported_position=std::atan2(control.estimate.axis.y,control.estimate.axis.x);
        t.reported_speed=control.estimate.turn/(tick*local.tracker.pairs);
        t.residual=control.estimate.residual;
        t.read_q=control.frame.current.x;t.read_u=control.frame.current.y;t.kcl=control.kcl;
        t.act_vq=pulse.volts.x;t.act_vu=pulse.volts.y;
        t.limited=pulse.limited;t.clip=current.clip;
        auto acquire=[&](int n,Converter &adc,const Phases &amp,const Phases &pole) {
            front.read(i,n,adc,amp,pole);
        };
        bridge.rail=cmd[2];
        need(cmd[2]>1. && cmd[2]<100.,"supply");
        t.avg_a=current.sum[0]*double(local.cal.amperes[0])/bench::N;
        t.avg_b=current.sum[1]*double(local.cal.amperes[1])/bench::N;
        t.avg_c=current.sum[2]*double(local.cal.amperes[2])/bench::N;
        const double v[3]={t.avg_a,t.avg_b,t.avg_c};
        double target[3]{};
        rotation::Interval piece{};
        for(int j=0;j<3;j++) {
            unsigned sent[3]{};
            unsigned n=3*i+unsigned(j);
            int predicted[3]{};
            if(tuning.strategy>=EC_PREDICT) {
                why=e_anticipate(&guide->model,&tuning,&guide->motion,&local.tracker,&control.frame,
                                       pulse.width[j],unsigned(j),predicted);
                if(why)return fault(i,why);
            }
            for(int h=0;h<3;h++) {
                int polarity=v[h]>0.?1:(v[h]<0.?-1:0);
                unsigned limited=0;
                unsigned wanted=pulse.width[j][h];
                EError step=errors[h];
                step.loss=std::clamp(step.loss+predicted[h],-int(EC_NUDGE),int(EC_NUDGE));
                why=e_adjust(&tuning,&step,wanted,polarity,&sent[h],&limited);
                errors[h].carry=step.carry;
                if(why)return fault(i,why);
                log.clipped+=limited;
                if(limited)t.limited=1.;
                t.counts[j][h]=wanted;
                target[h]+=double(wanted)/4200.;
                log.correction=std::max(log.correction,std::abs(double(sent[h])-wanted));
            }
            Crossings crossings[3]{};
            auto current_period=bridge.solve(ref,j,sent,crossings,acquire);
            const auto &b=current_period;
            piece.average+=b.average;piece.flux+=b.flux;piece.Nm_s+=b.Nm_s;
            piece.net+=b.net;piece.shaft+=b.shaft;piece.dissipation+=b.dissipation;
            piece.storage+=b.storage;piece.square_sum+=b.square_sum;
            piece.peak_Nm=std::max(piece.peak_Nm,b.peak_Nm);
            piece.peak_A=std::max(piece.peak_A,b.peak_A);
            auto &capture=recent[n%6];
            capture.scale=input.bus;
            for(int h=0;h<3;h++) {
                auto &record=capture.phase[h];
                auto &z=crossings[h];
                EEdges e=probe.sample_point(z,int(n*3u)+h);
                why=e_readback(&tuning,&e,sent[h],&record);
                log.multiple+=z.changes!=2;
                double estimate=record.width*(timer/8.);
                double wanted=2*timer*pulse.width[j][h];
                double requested=2*timer*sent[h];
                log.sent[j][h]=sent[h];
                log.actual[j][h]=z.area;log.observed_time[j][h]=estimate;
                log.rise[j][h]=e.rise;log.fall[j][h]=e.fall;
                double m=(estimate-z.area)*1.e9;
                double u=(wanted-z.area)*1.e9;
                double y=(requested-z.area)*1.e9;
                log.observed+=m*m;log.wanted+=u*u;log.delivered+=y*y;
                log.measured_ns+=m;log.requested_ns+=u;log.applied_ns+=y;
                log.top_ms=std::max(log.top_ms,std::abs(m));
                log.top_cmd=std::max(log.top_cmd,std::abs(u));
                log.top_applied=std::max(log.top_applied,std::abs(y));
                log.events++;
                if(why && (tuning.sense || tuning.strategy==EC_BLOCK || tuning.strategy==EC_SLOT ||
                           tuning.strategy==EC_RESIDUAL)) {
                    totals.peak=std::max(totals.peak,piece.peak_A);
                    return fault(i,why);
                }
                if(tuning.strategy==EC_SLOT || tuning.strategy==EC_RESIDUAL) {
                    int error=std::clamp(record.error+predicted[h],-int(EC_NUDGE),int(EC_NUDGE));
                    why=e_update(&tuning,&errors[h],error);
                    if(why)return fault(i,why);
                }
            }
        }
        double norm=1./tick;
        t.accepted=1.;
        t.q=piece.average.real()*norm;
        t.u=piece.average.imag()*norm*(bridge.winding.pair<0?-1.:1.);
        t.peak=piece.peak_A;t.torque=piece.Nm_s*norm;t.instant=piece.peak_Nm;
        t.net_W=piece.net*norm;t.dissipated_W=piece.dissipation*norm;
        t.field_W=piece.storage*norm;t.shaft_W=piece.shaft*norm;
        t.balance=piece.residual();
        t.rms_sum=piece.square_sum*norm;
        t.truth_emf_q=piece.flux.real()*norm;
        t.truth_emf_u=piece.flux.imag()*norm*(bridge.winding.pair<0?-1.:1.);
        t.width_a=target[0];t.width_b=target[1];t.width_c=target[2];
        t.rail_a=cmd[1]*target[0];t.rail_b=cmd[1]*target[1];t.rail_c=cmd[1]*target[2];
        need(std::isfinite(t.torque) && t.peak<10000. && std::isfinite(t.balance),"divergence");
        totals.peak=std::max(totals.peak,t.peak);
        totals.conservation=std::max(totals.conservation,std::abs(t.balance));
        if(t.torque*cmd[0]<0. && totals.first_wrong<0.)totals.first_wrong=i;
        if(t.peak>local.drive.ceiling && totals.first_high<0.)totals.first_high=i;
        totals.limit_count+=t.limited;
        return 0;
    }
};
}

extern "C" int terminals(const double *model,int cols,const ETracker *g,const EAngleArrival *arrival,
              const double *truth,const double *,const double *requests,int n,int prep,
              unsigned clock,std::uint64_t seed,int failure,int start,double *r,int nr,double *trace,int width,
              const double *choice,int fields,const double *driver,int variables,double *detail_log,int stride) {
    using namespace detail;
    if(cols!=int(sizeof(Settings)/sizeof(double)) || nr!=int(sizeof(bench::Result)/sizeof(double)) ||
       width!=int(sizeof(Record)/sizeof(double)) || variables!=int(sizeof(Configuration)/sizeof(double)) ||
       stride!=int(sizeof(Feedback)/sizeof(double)) || prep<20 || n<=0 || n>30000 ||
       fields<19 || fields>E_LOOK+19)return -2;
    for(int k=0;k<cols;k++)if(!std::isfinite(model[k]) || std::abs(model[k])>1.e6)return -3;
    for(int k=0;k<fields;k++)if(!std::isfinite(choice[k]) || std::abs(choice[k])>5.e9)return -4;
    for(int k=0;k<variables;k++)if(!std::isfinite(driver[k]) || std::abs(driver[k])>1.e7)return -5;
    Configuration q{};
    Settings w{};
    std::memcpy(&q,driver,sizeof(q));std::memcpy(&w,model,sizeof(w));
    Choice plan;
    if(!plan.prepare(choice,fields,q))return -6;
    try {
        Runner runner(plan,w,*g,q,seed,failure,start);
        bool valid=true;
        for(int i=0;i<prep;i++) {
            EEstimate ignored;
            unsigned why=e_track(g,&runner.memory.shaft,&arrival[i],clock+50u*i,runner.local.back,&ignored);
            if(why && why!=ET_WARM) {
                runner.totals.fault=why<<8;runner.totals.at=i-prep;valid=false;break;
            }
        }
        for(int i=0;i<n && valid;++i) {
            Point curve[lattice+3];
            std::memcpy(curve,truth+5*lattice*i,sizeof(curve));
            Record result{};
            Feedback report{};
            auto code=runner.row(unsigned(i),arrival+i+prep,curve,requests+i*4,
                                   clock+50u*(i+prep),result,report);
            std::memcpy(trace+i*width,&result,sizeof(result));
            std::memcpy(detail_log+i*stride,&report,sizeof(report));
            valid=!code;
        }
        std::memcpy(r,&runner.totals,sizeof(runner.totals));
    } catch(const std::exception &){return -1;}
    return 0;
}
