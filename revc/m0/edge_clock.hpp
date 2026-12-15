// Run the receiver's Armv6-M machine instructions on the edge times
// before the simulated drivers. The clock generator and capture input
// are test models. The controller itself never supplies the expected ID.
#pragma once
#include "processor.hpp"
#include "verify_pulse.c"

struct PulseClock : WitnessCPU {
    explicit PulseClock():WitnessCPU("width.text") {}
    PulseVerdict check(const PulseSnapshot& sample) {
        PulseVerdict host{},seen{};
        verify_pulse(&sample,&host);
        ok(uc_mem_write(u,frame,&sample,sizeof(sample)));
        std::memset(&seen,0xff,sizeof(seen));
        ok(uc_mem_write(u,answer,&seen,sizeof(seen)));
        put(UC_ARM_REG_R0,frame);put(UC_ARM_REG_R1,answer);
        put(UC_ARM_REG_SP,stack);put(UC_ARM_REG_LR,done|1);
        costs={};
        ok(uc_emu_start(u,code|1,done,0,12000));
        unsigned pc,sp;
        ok(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        ok(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !costs.n || costs.invalid || costs.next==done)
            throw std::runtime_error("time observer");
        ++costs.redirect;
        ok(uc_mem_read(u,answer,&seen,sizeof(seen)));
        if(std::memcmp(&host,&seen,sizeof(seen)))throw std::runtime_error("pulse code mismatch");
        return seen;
    }
};

struct PulseExperiment {
    PulseClock observer{};
    unsigned delayed=0,mask=0,start=0,span=0;
    double ticks_per_epoch=0.,initial=0.;
    std::string fault;
    unsigned prior[17][3]{};
    void setup(Circuit& rig) {
        require(bool(std::cin>>delayed>>mask>>start>>span>>ticks_per_epoch>>initial>>fault)
            && delayed<=16 && mask<=7 && start>=64 && start<3000 && span<=2000 &&
            ticks_per_epoch>=3733. && ticks_per_epoch<=4001. && initial>=0. && initial<1.,
            "witness input");
        for(auto& v:rig.ctrl.pending)v-=9u*rig.ctrl.cfg.division;
    }
    void insert(Controller& c,unsigned j) {
        // A fixture invariant on the original command before fault injection.
        // Do not feed these values to the observer.
        const int states[16]={-9,-3,3,-9,-3,9,-9,3,-3,9,3,-9,9,-3,3,9};
        int offset=states[j%16];
        auto extrema=std::minmax_element(c.pending,c.pending+3);
        int total=int(*extrema.first+*extrema.second);
        require(std::abs(total-16*(1400+2*offset))<=1,"uncoded duty width");
        for(unsigned k=0;k<3;k++) {
            prior[j%17][k]=c.pending[k];
            if(j>=start && (!span || j-start<span) && (mask&(1u<<k))) {
                c.pending[k]=prior[(j+17-delayed)%17][k];
                if(fault=="offset")c.pending[k]+=2u*c.cfg.division;
            }
        }
    }
    void capture(Circuit& rig,unsigned j,const std::vector<Circuit::Event>& events) {
        auto& c=rig.ctrl;
        for(auto& v:c.observe)v=0;
        if(!rig.active)return;
        // Form the epoch in millionths of a local clock to avoid
        // subtracting a rounded double at an exact capture boundary.
        int64_t increment=std::llround(1.e6*ticks_per_epoch);
        int64_t now=std::llround(1.e6*initial)+increment*int64_t(j);
        double anchor=double(now)/1.e6;
        PulseSnapshot x{};
        x.period=unsigned(std::floor(anchor)-std::floor(double(now-increment)/1.e6));
        x.phase=j%16;
        double rising[3]{},falling[3]{};
        for(auto& e:events) {
            if(e.t>=frame_s/3)break;
            if(e.type!=Circuit::OPEN && e.type!=Circuit::CLOSE)continue;
            for(int k=0;k<3;k++)if(e.word==(1u<<k)) {
                double at=std::floor(anchor+e.t*ticks_per_epoch/frame_s);
                if(e.type==Circuit::CLOSE)rising[k]=at;
                else falling[k]=at;
            }
        }
        for(unsigned k=0;k<3;k++)if(falling[k]>rising[k] && rising[k]>=std::floor(anchor)) {
            x.width[k]=unsigned(falling[k]-rising[k]);
            x.valid|=1u<<k;
        }
        if(j>=start) {
            if(fault=="missing")x.valid&=~1u;
            if(fault=="swap")std::swap(x.width[0],x.width[1]);
            if(fault=="skip")x.phase=(j+1)%16;
        }
        auto answer=observer.check(x);
        c.observe[0]=x.period;
        c.observe[1]=x.phase;
        c.observe[2]=x.valid;
        for(unsigned k=0;k<3;k++)c.observe[3+k]=x.width[k];
        c.observe[6]=int(answer.bad);
        c.observe[7]=answer.discrepancy;
        c.observe[8]=int(observer.costs.busy());
        c.observe[9]=int(observer.costs.extra());
    }
};
