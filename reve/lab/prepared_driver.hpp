#pragma once
/* Includes the original bridge via the checked timer scale adapter. */
#include "short_case.h"
#include <array>
#include <cstdio>
#include <unistd.h>
#include <memory>

namespace short_test {
using namespace slots;
struct Close {void operator()(FILE *file)const {std::fclose(file);}};
template<class T>
void copy(std::FILE *f,const T &v) {
    static_assert(std::is_trivially_copyable_v<T>);
    need(std::fwrite(&v,sizeof(v),1,f)==1,"short write");
}
struct Snapshot {
    std::unique_ptr<FILE,Close> file;
    bool selected=false;
    int calls=0;
    void open(int fd,int first) {
        if(fd>=0) {
            file.reset(fdopen(dup(fd),"ab"));need(file!=nullptr,"no file");
            if(first)copy(file.get(),std::array<unsigned,6>{
                  0x414d3445u,0,sizeof(EPlan),sizeof(ESWord),sizeof(ESBody),sizeof(ESAnswer)});
        }
    }
    unsigned execute(const EPlan &plan,const ESWord &x,ESBody &history,ESAnswer &r) {
        auto f=file.get();
        if(selected) {copy(f,plan);copy(f,x);copy(f,history);copy(f,r);}
        es_step(&plan,&x,&history,&r);
        if(selected) {copy(f,history);copy(f,r);calls++;}
        return r.fault;
    }
};

/* Connect the same framed data as the original carrier trial. The run
   owns all physical state. No control function receives the fixture. */
struct Prepared {
    State &v;
    EPlan plan{};
    ESBody state{};
    Snapshot trace{};
    Prepared(State &main,unsigned policy,float mix):v(main) {
        auto &x=v.core;
        auto &m=*x.guide;
        state.h.control=x.memory;
        plan.p={x.local,m.motion,m.prediction,m.init,m.heading,v.mode,v.tuning,m.time,m.model};
        need(ep_plan(&plan,policy,mix),"invalid profile");
    }
    unsigned row(unsigned i,const EAngleArrival *reading,const Point *ref,const double *command,
                 unsigned clock,Record &t,Extra &extra) {
        auto &c=v.core;
        const auto &profile=plan.p.cycle;
        EPRequest msg{};
        msg.now=clock;msg.sequence=i+1u;msg.permit=unsigned(command[3]);
        msg.command=float(command[0]);msg.supply=float(command[1]);msg.reading=*reading;
        EIntegral full{};
        c.front.prepare(i,profile.cal,full);
        if(plan.method==EP_FULL)msg.current=full;
        ESWord call{};
        ESAnswer answer{};
        call.task=EP_ANGLE;call.header=msg;
        unsigned code=trace.execute(plan,call,state,answer);
        if(code)return c.fault(i,code);
        auto &history=state.h;
        extra.angle_correction=history.angle;
        extra.raw=history.turn;
        t.stamp=tick*i;t.command=command[0];t.bus=command[2];
        t.reported_position=std::atan2(history.axis.y,history.axis.x);
        t.reported_speed=history.turn/(tick*profile.tracker.pairs);
        EFrame prior{};
        prior.axis=history.axis;prior.turn=history.turn;
        float kcl=0.f;
        // This read is diagnostic ground truth about all available codes.
        // Only EP_FULL uses the full window as an algorithm input.
        if(!e_aperture(&profile,&full,&prior,&kcl) && plan.method==EP_FULL)return c.fault(i,E_SAMPLE);
        t.kcl=kcl;t.read_q=prior.current.x;t.read_u=prior.current.y;
        auto sample=[&](int seq,Converter &adc,const Phases &in,const Phases &pole){
            c.front.read(i,seq,adc,in,pole);
        };
        c.bridge.rail=command[2];
        need(command[2]>1. && command[2]<100.,"supply");
        rotation::Interval piece{};
        for(unsigned j=0;j<3;j++) {
            int slot=int(3*i+j)-1;
            call.task=EP_PREP;
            code=trace.execute(plan,call,state,answer);
            if(code)return c.fault(i,code);
            EIntegral observed{};
            v.meter(slot,observed);
            call.task=EP_ISSUE;
            call.sample={i+1u,j,msg.permit,observed.taken,observed.clip,
                        {observed.sum[0],observed.sum[1],observed.sum[2]}};
            code=trace.execute(plan,call,state,answer);
            if(code)return c.fault(i,code);
            need(answer.valid==1u && divide_ticks==4,"missing pulse");
            auto &u=state.sent;
            for(int k=0;k<3;k++) {
                t.counts[j][k]=answer.width[k]*(1400./(float)EP_CODES);
            }
            Crossings edges[3]{};
            auto current=c.bridge.solve(ref,int(j),answer.width,edges,sample);
            extra.speed[j]=u.rate;
            extra.sample[j]=slot;
            extra.q[j]=current.average.real()/carrier;
            extra.u[j]=current.average.imag()/carrier*(c.bridge.winding.pair<0?-1.:1.);
            extra.amps[j]=u.current.x;
            extra.torque[j]=current.Nm_s*(1./carrier);
            extra.end_q[j]=c.bridge.winding.state.real();
            extra.peak[j]=current.peak_A;
            EPair volts=e_scale(e_clarke(u.uncorrected[0],u.uncorrected[1],u.uncorrected[2]),
                                history.bus/(float)EP_CODES);
            EPair local=e_mul(volts,e_inv(state.prep.send));
            t.act_vq+=local.x/3.;t.act_vu+=local.y/3.;
            t.limited+=u.limited>0;
            extra.issued[j]=local.x;
            extra.emf[j]=u.raw;
            extra.preset[j]=history.turn;
            piece.average+=current.average;piece.flux+=current.flux;
            piece.Nm_s+=current.Nm_s;piece.net+=current.net;piece.shaft+=current.shaft;
            piece.dissipation+=current.dissipation;
            piece.storage+=current.storage;piece.square_sum+=current.square_sum;
            piece.peak_Nm=std::max(piece.peak_Nm,current.peak_Nm);
            piece.peak_A=std::max(piece.peak_A,current.peak_A);
            c.totals.peak=std::max(c.totals.peak,piece.peak_A);
            if(piece.peak_A>profile.drive.ceiling && c.totals.first_high<0.)c.totals.first_high=i;
            call.task=EP_RETIRE;
            code=trace.execute(plan,call,state,answer);
            if(code)return c.fault(i,code);
        }
        const double norm=1./tick;
        t.accepted=1.;
        t.q=piece.average.real()*norm;t.u=piece.average.imag()*norm*(c.bridge.winding.pair<0?-1.:1.);
        t.peak=piece.peak_A;t.torque=piece.Nm_s*norm;t.instant=piece.peak_Nm;
        t.net_W=piece.net*norm;t.dissipated_W=piece.dissipation*norm;
        t.field_W=piece.storage*norm;t.shaft_W=piece.shaft*norm;
        t.balance=piece.residual();t.rms_sum=piece.square_sum*norm;
        t.truth_emf_q=piece.flux.real()*norm;t.truth_emf_u=piece.flux.imag()*norm;
        t.width_a=(t.counts[0][0]+t.counts[1][0]+t.counts[2][0])/4200.;
        t.width_b=(t.counts[0][1]+t.counts[1][1]+t.counts[2][1])/4200.;
        t.width_c=(t.counts[0][2]+t.counts[1][2]+t.counts[2][2])/4200.;
        t.rail_a=command[1]*t.width_a;t.rail_b=command[1]*t.width_b;t.rail_c=command[1]*t.width_c;
        need(std::isfinite(t.torque) && t.peak<10000. && std::abs(t.balance)<1.e-9,"divergence");
        c.totals.conservation=std::max(c.totals.conservation,std::abs(t.balance));
        if(t.torque*command[0]<0. && c.totals.first_wrong<0.)c.totals.first_wrong=i;
        c.totals.limit_count+=t.limited>0.;
        return 0;
    }
};
}
