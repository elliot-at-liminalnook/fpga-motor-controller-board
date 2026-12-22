#pragma once
#include "rotary.hpp"
#include "supply.hpp"
#include <vector>
namespace assembly {
using rotation::tick;
using rotation::need;
struct Report {
    double q,u,peak,torque,net,shaft,clips,command,control;
};
struct Channel {
    const rotary::Buffers *cfg=nullptr;
    feed::Local path;
    const double *motion=nullptr;
    Report *report=nullptr;
    std::vector<std::byte> stack;
    float blend=-1.;
    int count=0,valid=0;

    void run() {
        rotary::Axis drive(*cfg);
        for(int i=0;i<count;++i){
            auto v=motion+6*i;
            auto a=drive.next(v[0],v[1],v[2],v[3],v[4],path.read());
            if(drive.fault){clocked->code=int(drive.fault);return;}
            path.finish(i);
            report[i]={a.q,a.u,a.peak,a.torque,a.net_W,a.shaft_W,a.clip,a.command,a.bus};
            ++valid;
        }
    }
};
static thread_local Channel *ports=nullptr;
static void worker(){
    const int i=clocked->active;
    try {ports[i].run();}
    catch(const Cancel&){}
    catch(const feed::Break &stop){clocked->code=8000+stop.reason;}
    catch(const std::exception& e){
        std::fprintf(stderr,"drive error %s\n",e.what());clocked->code=-6;
    }
    clocked->ended[i]=true;
}
struct Combined {
    Channel port[maximum];
    Driver execution;
    Central bus;
    int size=0;
    explicit Combined(int number):size(number) {
        clocked=&execution;ports=port;
    }
    ~Combined() {feed::selected=nullptr;ports=nullptr;clocked=nullptr;}
    void make(int i){
        auto &u=execution.task[i];
        auto &memory=port[i].stack;
        memory.resize(1024u*1024u);
        need(!getcontext(&u),"context initialization");
        u.uc_stack.ss_sp=memory.data();
        u.uc_stack.ss_size=memory.size();
        u.uc_stack.ss_flags=0;
        u.uc_link=&execution.parent;
        makecontext(&u,worker,0);
    }
    void wake(int i) {
        execution.active=i;
        feed::selected=&port[i].path;
        share=port[i].blend;
        if(swapcontext(&execution.parent,&execution.task[i]))std::terminate();
    }
    void dispatch(int n,int slices,Sample *logs) {
        const double dt=tick/slices;
        const int count=n*slices;
        for(int k=0;k<count && !execution.code;k++){
            execution.boundary=(k+1)*dt;
            double total=0.,receiving=0.,returning=0.;
            for(int i=0;i<size;++i)total+=port[i].path.m.amp;
            bus.compare(k*dt);
            execution.applied=bus.solve(dt,total).volts;
            for(int i=0;i<size;++i){
                execution.demand=0.;
                wake(i);
                if(execution.code)break;
                if(execution.ended[i]!=(k==count-1) ||
                    std::abs(port[i].path.m.elapsed-execution.boundary)>1.e-12) {
                    execution.code=-8;break;
                }
                if(execution.demand>0.)receiving+=execution.demand;
                else returning-=execution.demand;
            }
            if(execution.code)break;
            bus.update(dt,execution.boundary,execution.applied,
                       (receiving-returning)/dt,receiving/dt,returning/dt);
            if(k%slices==slices-1)logs[k/slices]=bus.finish(tick);
            if(bus.s.volts<8. || bus.s.volts>58.)execution.code=8058;
        }
        // Unwind all live per-axis objects on a partial simulation. A
        // cancelled context must never advance an unobserved tick.
        for(int i=0;i<size;++i) if(!execution.ended[i]){
            need(execution.code,"unfinished drive");
            if(!port[i].path.lines)continue;
            wake(i);
            need(execution.ended[i],"abandoned drive");
        }
    }
};
extern "C" int e_shared_run(int number,int count,int slices,const int *keys,const double *chain,
                  const rotary::Buffers *buffers,const double *lines,const double *settings,
                  const double *motions,Sample *logs,double *summary,feed::Trace *traces,
                  Report *report,double *meters) {
    try {
        if(!keys||!chain||!buffers||!lines||!settings||!motions||!logs||!summary||
             !traces||!report||!meters||number<1||number>maximum||count<1||count>50000||
             slices<1||slices>1500||clocked)return -1;
        const std::size_t widths[]={sizeof(Network),sizeof(feed::Config),sizeof(Sample),
            sizeof(Status),sizeof(feed::Trace),sizeof(Report),sizeof(feed::Meter)};
        for(int i=0;i<7;++i)if(keys[i]*sizeof(double)!=widths[i])return -2;
        Combined group(number);
        Network input{};
        std::memcpy(&input,chain,sizeof(input));
        group.bus.reset(input);
        for(int i=0;i<number;++i){
            auto &a=group.port[i];
            a.cfg=buffers+i;a.count=count;a.blend=float(settings[i]);
            a.report=report+i*count;
            a.motion=motions+i*count*6;
            feed::Config load{};
            std::memcpy(&load,lines+keys[1]*i,sizeof(load));
            a.path.start(load,traces+i*count,count,nullptr,0);
            group.make(i);
        }
        group.dispatch(count,slices,logs);
        std::memcpy(summary,&group.bus.s,sizeof(group.bus.s));
        for(int i=0;i<number;++i)
            std::memcpy(meters+i*keys[6],&group.port[i].path.m,sizeof(feed::Meter));
        return group.execution.code;
    }catch(const std::exception& ex) {
        std::fprintf(stderr,"shared supply error %s\n",ex.what());return -9;
    }
}
}

// Replay prescribed current through the same supply equations. No drive.
// This deliberately bypasses switching so an independent RC solution applies.
extern "C" int e_source_open(int count,double dt,const double *settings,int n,
                             const double *load,double *output) {
    using namespace assembly;
    if(!settings||!output||!load||n*sizeof(double)!=sizeof(Network)||
       count<=0||count>500000||!(dt>0.))return -1;
    Network input{};
    std::memcpy(&input,settings,sizeof(input));
    Central bus;
    bus.reset(input);
    for(int k=0;k<count;k++) {
        bus.compare(k*dt);
        auto f=bus.solve(dt,load[k]);
        bus.update(dt,(k+1)*dt,f.volts,load[k],std::max(load[k],0.),std::max(-load[k],0.));
        double *row=output+5*k;
        row[0]=bus.s.volts;row[1]=bus.s.forward;row[2]=bus.s.backward;
        row[3]=bus.s.dump;row[4]=bus.s.copper;
    }
    return 0;
}
