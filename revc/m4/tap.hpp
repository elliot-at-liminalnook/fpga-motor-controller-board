// Execute the recorder in an instrumented Thumb context. This models
// a time slot and disjoint memory, not MPU programming or bus arbitration.
#pragma once
#include "trace_cost.hpp"
#include "record.c"
#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <cstring>

struct RecordCPU:Cortex {
    TraceCost costs;
    uc_hook access{};
    bool incorrect=false;
    unsigned deepest=0,steps=0,maximum=0,nominal=0;
    static bool inside(uint64_t at,unsigned n,uint64_t begin,unsigned size) {
        return at>=begin && n<=size && at-begin<=size-n;
    }
    static void watch(uc_engine*,uc_mem_type kind,uint64_t at,int size,int64_t,void* opaque) {
        auto& self=*static_cast<RecordCPU*>(opaque);
        if(inside(at,size,stack-512,512)) {
            self.deepest=std::max(self.deepest,unsigned(stack-at));
            return;
        }
        if(inside(at,size,cfg,sizeof(Recorder)) || inside(at,size,answer,sizeof(Readout)))return;
        if(kind==UC_MEM_READ && inside(at,size,frame,sizeof(Observe)))return;
        self.incorrect=true;
    }
    // Use the qualified build. The unrestricted binary disagrees under
    // memory tracing in Unicorn 2.1.4. See the two controls in flight.py.
    explicit RecordCPU(int access_mask=UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ):Cortex("record.text"),costs(*this,"record.cost") {
        static_assert(sizeof(Recorder)<frame-cfg && sizeof(Sample16)==16);
        if(access_mask)test(uc_hook_add(u,&access,access_mask,(void*)watch,this,1,0));
    }
    unsigned observe(Recorder& r,const Observe& x,Readout& response) {
        Recorder want=r;
        Readout expected{};
        record_step(&want,&x,&expected);
        test(uc_mem_write(u,cfg,&r,sizeof(r)));
        test(uc_mem_write(u,frame,&x,sizeof(x)));
        Readout poison;
        std::memset(&poison,0x55,sizeof(poison));
        test(uc_mem_write(u,answer,&poison,sizeof(poison)));
        reg(UC_ARM_REG_R0,cfg);reg(UC_ARM_REG_R1,frame);reg(UC_ARM_REG_R2,answer);
        reg(UC_ARM_REG_SP,stack);reg(UC_ARM_REG_LR,done|1);
        instructions=0;
        test(uc_emu_start(u,code|1,done,0,4000));
        uint32_t pc,sp;
        test(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        test(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || incorrect)throw std::logic_error("recorder access");
        test(uc_mem_read(u,cfg,&r,sizeof(r)));
        test(uc_mem_read(u,answer,&response,sizeof(response)));
        if(std::memcmp(&r,&want,sizeof(r)) || std::memcmp(&expected,&response,sizeof(response))) {
            auto locate=[](const void* a,const void* b,unsigned n) {
                for(unsigned i=0;i<n;i++)if(((const unsigned char*)a)[i]!=((const unsigned char*)b)[i]) {
                    std::cerr<<"at byte "<<i<<" got "<<int(((const unsigned char*)a)[i])
                             <<" expected "<<int(((const unsigned char*)b)[i])<<std::endl;
                    break;
                }
            };
            std::cerr<<"step "<<steps<<" tick "<<x.tick<<" flags "<<x.flags<<" code "<<x.code<<std::endl;
            locate(&r,&want,sizeof(r));locate(&response,&expected,sizeof(response));
            throw std::logic_error("recorder mismatch");
        }
        auto ticks=costs.finish(instructions);
        ++steps;
        nominal=std::max(nominal,ticks.nominal);
        maximum=std::max(maximum,ticks.busy);
        return ticks.busy;
    }
};
