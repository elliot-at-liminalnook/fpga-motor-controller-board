// Offline bank. Use the C plant and executed servo at each axis. The only
// interaction is a common source with energy storage, response and current cap.
#include "control.hpp"
#include <vector>
#include <memory>
namespace bank {
using namespace study;
struct Supply {
    double target,ohms,max_A,lag,cap,bias,steps,stiff,drain;
};
struct State {
    double energy,amps,input,sunk;
    State add(State k,double h) const {
        return {energy+h*k.energy,amps+h*k.amps,input+h*k.input,sunk+h*k.sunk};
    }
};
double voltage(const State& x,const Supply& s) {
    return std::sqrt(std::max(0.,2.*x.energy/s.cap));
}
State flow(const State& x,const Supply& s,double load) {
    double v=voltage(x,s);
    double ask=std::clamp((s.target-v)/s.ohms,0.,s.max_A);
    double input=v*x.amps;
    double dump=v*s.drain*std::max(0.,v-6.20);
    return {input-load-dump,(ask-x.amps)/s.lag,input,dump};
}
State step(State x,const Supply& s,double load) {
    if(s.stiff) {x.input+=dt*load;x.amps=load/s.target;return x;}
    double h=dt/s.steps;
    for(int j=0;j<int(s.steps);++j) {
        auto a=flow(x,s,load);
        auto b=flow(x.add(a,.5*h),s,load);
        auto c=flow(x.add(b,.5*h),s,load);
        auto d=flow(x.add(c,h),s,load);
        x=x.add(a,h/6.).add(b,h/3.).add(c,h/3.).add(d,h/6.);
    }
    return x;
}
struct Ledger {
    double volts,after,requested_W,rail_A,source_J,dump_J,residual_J,input_W;
};
int solve(int count,const double* conf,int size,const double* tables,
          int n,int frames,int width,const double* commands,int outputs,double* result,
          const double* setup,int dims,int span,double* ledger) {
    auto s=touch::unpack<Supply>(setup,dims);
    require(n>=1 && n<=16 && whole(s.steps,1,64) && s.cap>0. && s.ohms>0. && s.max_A>0.
            && s.target>5. && s.target<7. && s.lag>=5.e-6 && frames>0 && frames<=100000,
            "bank or rail limits");
    std::vector<Program> p;
    std::vector<std::unique_ptr<Candidate>> actors;
    for(int i=0;i<n;++i) {
        p.push_back(parse(count,conf+count*i,size,tables+3*size*i));
        require(p.back().r.brushed && p.back().w.bus==6.,"6 V brushed source only");
    }
    // Candidate holds references, so construct only after the final allocation.
    for(int i=0;i<n;++i)actors.push_back(std::make_unique<Candidate>(p[i]));
    double initial=.5*s.cap*s.target*s.target,used=0.;
    State x{initial,0.,0.,0.};
    for(int k=0;k<frames;++k) {
        double next=0.,v=voltage(x,s);
        for(int i=0;i<n;++i) {
            int index=i*frames+k;
            auto u=touch::unpack<Frame>(commands+index*width,width);
            require(u.supply==1.,"remove inconsistent source profile");
            u.supply=v/6.;
            auto z=actors[i]->step(u);
            next+=z.source;
            emit(z,outputs,result+index*outputs);
        }
        double load=(next-used)/dt+s.bias;
        double before=x.input;
        x=step(x,s,load);
        used=next;
        double value=voltage(x,s);
        Ledger row{v,value,load,x.amps,x.input,x.sunk,
             initial+x.input-used-x.sunk-dt*(k+1)*s.bias-x.energy,(x.input-before)/dt};
        emit(row,span,ledger+span*k);
        // Terminate at first out-of-model voltage. No speculation about operation there.
        if(value<4.5 || value>7.5)return k+1;
    }
    return 0;
}
}

extern "C" int d_bank(int nconf,const double* values,int nt,const double* maps,
                     int n,int frames,int width,const double* stim,int out,double* result,
                     const double* setup,int dims,int span,double* ledger,
                     char* reason,unsigned limit) {
    try {
        return bank::solve(nconf,values,nt,maps,n,frames,width,stim,out,result,setup,dims,span,ledger);
    } catch(const std::exception& e) {
        std::snprintf(reason,limit,"%s",e.what());
        return -1;
    }
}
extern "C" void d_rail(const double* config,int count,const double* load,double* result) {
    auto s=touch::unpack<bank::Supply>(config,9);
    bank::State x{.5*s.cap*s.target*s.target,0.,0.,0.};
    for(int i=0;i<count;++i) {
        x=bank::step(x,s,load[i]);
        result[2*i]=bank::voltage(x,s);result[2*i+1]=x.amps;
    }
}
