#pragma once
#include <cstddef>
#include "bank.h"
#include "trace_cost.hpp"

// Emulate the same call convention with a frame that models the circular
// memory arrangement. The simulated controller never writes to a device.
struct BankKernel : Cortex {
    TraceCost* timing=nullptr;
    explicit BankKernel(const char* path):Cortex(path) {
        static_assert(sizeof(SampleBank)==456 && offsetof(SampleBank,ring)==56 &&
                      offsetof(Measurements,raw)==28 && offsetof(SampleBank,dma)==28);
    }
    TraceCost::Window evaluate(const SampleBank& packet,History& state,Result& out) {
        test(uc_mem_write(u,frame,&packet,sizeof(packet)));
        test(uc_mem_write(u,history,&state,sizeof(state)));
        std::memset(&out,0xff,sizeof(out));
        test(uc_mem_write(u,answer,&out,sizeof(out)));
        reg(UC_ARM_REG_R0,cfg);reg(UC_ARM_REG_R1,frame);
        reg(UC_ARM_REG_R2,history);reg(UC_ARM_REG_R3,answer);
        reg(UC_ARM_REG_SP,stack);reg(UC_ARM_REG_LR,done|1);
        instructions=0;
        test(uc_emu_start(u,code|1,done,0,16000));
        uint32_t pc,sp;
        test(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        test(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        require(pc==done && sp==stack && instructions>0 && instructions<16000,"bank call");
        test(uc_mem_read(u,history,&state,sizeof(state)));
        test(uc_mem_read(u,answer,&out,sizeof(out)));
        return timing->finish(instructions);
    }
};

struct Candidate {
    BankKernel core;
    TraceCost cost;
    Candidate(const char* path,const char* costs):core(path),cost(core,costs) {core.timing=&cost;}
    History state{};
    Result result{};
    TraceCost::Window stats{};
};

struct Ring {
    SampleBank bank{};
    unsigned where=0,epoch=0,groups=0;
    void start(unsigned n,unsigned history) {
        groups=n;
        require(groups>=3 && groups<=20 && history<groups,"bad preamble");
        for(auto& v:bank.ring)v=0xffff;
        // Conversions which occurred in the modeled quiet interval.
        for(unsigned k=0;k<history;++k)
            for(unsigned j=0;j<5;++j)bank.ring[2*j*n+k]=2048;
        where=history;
    }
    void write(unsigned index,const sample* raw) {
        require(index==where%groups,"DMA order");
        for(unsigned j=0;j<5;++j)bank.ring[2*j*groups+where]=raw[j];
        where=(where+1)%(2*groups);
    }
    void snapshot(const Measurements& input) {
        std::memcpy(&bank,&input,offsetof(Measurements,raw));
        ++epoch;
        require(epoch==input.sequence && (where==groups || !where),"window read too early");
        for(unsigned j=0;j<5;++j)bank.left[j]=2*groups-where;
        bank.dma=where ? 0x55555u:0x33333u;
        bank.adc_bad=0;
        unsigned half=(epoch-1u)&1u;
        for(unsigned k=0;k<groups;++k)
            for(unsigned j=0;j<5;++j)
                require(bank.ring[(2*j+half)*groups+k]==input.raw[k][j],"DMA mismatch");
    }
};

inline void compare_host(const SampleBank& bank,unsigned n) {
    int a[5],b[5];
    unsigned x=sum_scalar(&bank,n,a),y=sum_pairs(&bank,n,b);
    require(bool(x)==bool(y) && (x || !std::memcmp(a,b,sizeof(a))),"packed sum");
}

inline void injected(Candidate& candidate,SampleBank bank,unsigned code,unsigned n) {
    History state=candidate.state;
    Result out{};
    candidate.core.evaluate(bank,state,out);
    if(out.stop!=code)std::cerr<<"bank fault "<<code<<" observed "<<out.stop<<" DMA "<<bank.dma
        <<" seq "<<bank.sequence<<" link "<<bank.adc_bad<<" n "<<n<<"\n";
    require(out.stop==code && !(out.pulse[0]|out.pulse[1]|out.pulse[2]),"missed bank fault");
    // The result must stay inhibited on a subsequent clean call.
    bank.sequence=state.previous+1u;
    bank.adc_bad=0;bank.ready=31;bank.enable=1;
    bank.dma=bank.sequence&1u ? 0x55555u:0x33333u;
    for(auto& v:bank.left)v=(bank.sequence&1u ? n:2*n);
    for(auto& v:bank.ring)v=2048;
    require(window_ready(&bank,n),"unclean test window");
    candidate.core.evaluate(bank,state,out);
    require(out.stop==code && !(out.pulse[0]|out.pulse[1]|out.pulse[2]),"bank auto-resume");
}
