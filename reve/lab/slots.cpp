/* Multirate command and current fixture. This consumes the same ADC words and
   rotor telegrams as terminal.cpp. Each actuation has a slot-sized deadline. */
#include "terminal.cpp"
#include "../controller/carrier.h"

namespace slots {
using namespace detail;
struct Extra {
    double angle_correction,raw;
    double speed[3],q[3],u[3],amps[3],torque[3],end_q[3],peak[3],issued[3];
    double sample[3],emf[3],preset[3];
};
struct Tuning {
    double lag,size,kq,ku,ki,position,line,gate;
    double tap[EV_STORE];
    double first,length;
    ECarrier get() const {
        need(lag>=0. && lag<=1. && size>=0. && size<=double(EV_STORE),"carrier");
        ECarrier t{};
        t.wait=unsigned(lag);t.kp_q=float(kq);t.kp_u=float(ku);t.ki=float(ki);
        t.count=unsigned(size);
        need(first>=0. && first<=12. && first==std::floor(first) &&
             length>=1. && length<=25. && length==std::floor(length),"aperture");
        t.first=unsigned(first);t.length=unsigned(length);
        for(unsigned i=0;i<t.count;i++)t.weight[i]=float(tap[i]);
        need(e_carrier_ok(&t),"coefficients");
        return t;
    }
    ERegulator schedule() const {
        need(gate>=0. && gate<=2.,"speed gate");
        return {float(kq),float(ku),float(position),unsigned(gate)};
    }
};
struct State {
    Runner core;
    ECarrier tuning;
    ERegulator mode;
    ECarrierState motor{};
    explicit State(const Choice &plan,const Settings &m,const ETracker &track,
           const Configuration &q,std::uint64_t seed,int failure,int start,const Tuning &policy):
           core(plan,m,track,q,seed,failure,start),tuning(policy.get()),mode(policy.schedule()) {
        need(plan.time.strategy==EC_PREDICT || plan.time.strategy==EC_NONE,"software only");
        need(!plan.time.sense,"no terminal comparators");
    }
    void meter(int slot,EIntegral &result) const {
        auto &a=core.front;
        auto cal=core.local.cal;cal.count=tuning.length;
        e_begin(&result);
        int zero[3]{};
        for(unsigned j=tuning.first;j<tuning.first+tuning.length;j++) {
            auto *z=slot<0?zero:a.block[(slot/3)%3][(slot%3)*25+j].adc;
            e_measure(&result,&cal,z);
        }
    }
    unsigned row(unsigned i,const EAngleArrival *reading,const Point *ref,const double *command,
          unsigned clock,Record &t,Extra &extra) {
        auto &c=core;
        auto &g=*c.guide;
        auto &profile=c.local;
        EIntegral aperture{};
        c.front.prepare(i,profile.cal,aperture);
        ECycleInput input{clock,i+1u,unsigned(command[3]),float(command[0]),float(command[1]),
                               &aperture,reading};
        if(input.permit!=1u)return c.fault(i,E_REFUSED);
        EEstimate reference{};
        EMotionEvent motion{};
        unsigned status=e_heading(&profile,&c.memory,&input,&reference,&g.motion,
              &c.view,g.prediction.count?&g.prediction:nullptr,&motion,&g.init,&g.heading,&mode);
        if(status)return c.fault(i,status);
        extra.angle_correction=motion.projection;
        extra.raw=motion.encoder;
        t.stamp=tick*i;t.command=command[0];t.bus=command[2];
        t.reported_position=std::atan2(reference.axis.y,reference.axis.x);
        t.reported_speed=reference.turn/(tick*profile.tracker.pairs);
        t.residual=reference.residual;
        EFrame prior{};
        prior.axis=reference.axis;prior.turn=reference.turn;
        float kcl=0.f;
        if(!e_aperture(&profile,&aperture,&prior,&kcl))return c.fault(i,E_SAMPLE);
        t.kcl=kcl;
        t.read_q=prior.current.x;t.read_u=prior.current.y;
        auto sample=[&](int seq,Converter &adc,const Phases &in,const Phases &pole){
            c.front.read(i,seq,adc,in,pole);
        };
        c.bridge.rail=command[2];
        need(command[2]>1. && command[2]<100.,"supply");
        EAction all{};
        double target[3]{};
        rotation::Interval piece{};
        for(unsigned j=0;j<3;j++) {
            int slot=int(3*i+j)-int(tuning.wait)-1;
            EIntegral observed{};
            meter(slot,observed);
            ECarrierOutput y{};
            status=e_carrier(&profile,&g.motion,&tuning,&motor,&input,&reference,&observed,j,&y);
            if(status) {
                need(!y.drive.valid,"stale slot command");
                return c.fault(i,status);
            }
            need(y.drive.valid==1u,"missing slot");
            auto &pulse=y.drive;
            t.limited+=pulse.limited>0;
            t.act_vq+=pulse.volts.x/3.;t.act_vu+=pulse.volts.y/3.;
            int predicted[3]{};
            if(g.time.strategy==EC_PREDICT) {
                status=e_anticipate(&g.model,&g.time,&g.motion,&profile.tracker,&y.frame,
                                pulse.width[0],0u,predicted);
                if(status)return c.fault(i,status);
            }
            unsigned sent[3];
            for(int k=0;k<3;k++) {
                unsigned n=pulse.width[0][k];
                all.width[j][k]=n;
                t.counts[j][k]=n;
                target[k]+=double(n)/4200.;
                auto &error=c.errors[k];
                error.loss=predicted[k];
                unsigned clipped=0;
                status=e_adjust(&g.time,&error,n,0,&sent[k],&clipped);
                if(status)return c.fault(i,status);
                t.limited+=clipped>0;
            }
            Crossings edges[3]{};
            auto current=c.bridge.solve(ref,int(j),sent,edges,sample);
            extra.speed[j]=y.rate;
            extra.sample[j]=slot;
            extra.q[j]=current.average.real()/carrier;
            extra.u[j]=current.average.imag()/carrier*(c.bridge.winding.pair<0?-1.:1.);
            extra.amps[j]=y.frame.current.x;
            extra.torque[j]=current.Nm_s/carrier;
            extra.end_q[j]=c.bridge.winding.state.real();
            extra.peak[j]=current.peak_A;
            extra.issued[j]=pulse.volts.x;
            extra.emf[j]=y.raw;
            extra.preset[j]=reference.turn;
            piece.average+=current.average;piece.flux+=current.flux;
            piece.Nm_s+=current.Nm_s;
            piece.net+=current.net;piece.shaft+=current.shaft;
            piece.dissipation+=current.dissipation;
            piece.storage+=current.storage;piece.square_sum+=current.square_sum;
            piece.peak_Nm=std::max(piece.peak_Nm,current.peak_Nm);
            piece.peak_A=std::max(piece.peak_A,current.peak_A);
            c.totals.peak=std::max(c.totals.peak,piece.peak_A);
            if(piece.peak_A>profile.drive.ceiling && c.totals.first_high<0.)c.totals.first_high=i;
        }
        e_issued(&profile,&all,input.bus,&c.view.observer);
        const double norm=1./tick;
        t.accepted=1.;
        t.q=piece.average.real()*norm;t.u=piece.average.imag()*norm*(c.bridge.winding.pair<0?-1.:1.);
        t.peak=piece.peak_A;t.torque=piece.Nm_s*norm;t.instant=piece.peak_Nm;
        t.net_W=piece.net*norm;t.dissipated_W=piece.dissipation*norm;
        t.field_W=piece.storage*norm;t.shaft_W=piece.shaft*norm;
        t.balance=piece.residual();t.rms_sum=piece.square_sum*norm;
        t.truth_emf_q=piece.flux.real()*norm;
        t.truth_emf_u=piece.flux.imag()*norm*(c.bridge.winding.pair<0?-1.:1.);
        t.width_a=target[0];t.width_b=target[1];t.width_c=target[2];
        t.rail_a=command[1]*target[0];t.rail_b=command[1]*target[1];t.rail_c=command[1]*target[2];
        need(std::isfinite(t.torque) && t.peak<10000. && std::isfinite(t.balance),"divergence");
        c.totals.conservation=std::max(c.totals.conservation,std::abs(t.balance));
        if(t.torque*command[0]<0. && c.totals.first_wrong<0.)c.totals.first_wrong=i;
        c.totals.limit_count+=t.limited>0.;
        return 0;
    }
};
}

extern "C" int carriers(const double *model,int cols,const ETracker *g,const EAngleArrival *arrival,
              const double *truth,const double *,const double *requests,int n,int prep,
              unsigned clock,std::uint64_t seed,int failure,int start,double *r,int nr,double *trace,int width,
              const double *choice,int fields,const double *driver,int variables,double *out,int stride,
              const double *knobs,int length) {
    using namespace slots;
    if(cols!=int(sizeof(Settings)/sizeof(double)) || nr!=int(sizeof(bench::Result)/sizeof(double)) ||
       width!=int(sizeof(Record)/sizeof(double)) || variables!=int(sizeof(Configuration)/sizeof(double)) ||
       stride!=int(sizeof(Extra)/sizeof(double)) || prep<20 || n<=0 || n>30000 ||
       fields<19 || fields>E_LOOK+19 || length!=int(sizeof(Tuning)/sizeof(double)))return -2;
    for(int k=0;k<cols;k++)if(!std::isfinite(model[k]) || std::abs(model[k])>1.e6)return -3;
    for(int k=0;k<fields;k++)if(!std::isfinite(choice[k]) || std::abs(choice[k])>5.e9)return -4;
    for(int k=0;k<variables;k++)if(!std::isfinite(driver[k]) || std::abs(driver[k])>1.e7)return -5;
    for(int k=0;k<length;k++)if(!std::isfinite(knobs[k]) || std::abs(knobs[k])>1.e7)return -6;
    Configuration q{};
    Settings w{};
    Tuning policy{};
    std::memcpy(&q,driver,sizeof(q));std::memcpy(&w,model,sizeof(w));std::memcpy(&policy,knobs,sizeof(policy));
    Choice plan;
    if(!plan.prepare(choice,fields,q))return -7;
    try {
        State run(plan,w,*g,q,seed,failure,start,policy);
        auto &runner=run.core;
        for(int i=0;i<prep;i++) {
            EEstimate ignored;
            unsigned why=e_track(g,&runner.memory.shaft,&arrival[i],clock+50u*i,runner.local.back,&ignored);
            if(why && why!=ET_WARM) {
                runner.totals.fault=why<<8;runner.totals.at=i-prep;break;
            }
        }
        for(int i=0;i<n && !runner.totals.fault;++i) {
            Point curve[lattice+3];
            std::memcpy(curve,truth+5*lattice*i,sizeof(curve));
            Record result{};
            Extra report{};
            run.row(unsigned(i),arrival+i+prep,curve,requests+i*4,clock+50u*(i+prep),result,report);
            std::memcpy(trace+i*width,&result,sizeof(result));
            std::memcpy(out+i*stride,&report,sizeof(report));
        }
        std::memcpy(r,&runner.totals,sizeof(runner.totals));
    } catch(const std::exception &){return -1;}
    return 0;
}
