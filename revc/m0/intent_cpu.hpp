#pragma once
#include "processor.hpp"
#include "intention.c"
#include <iostream>

struct PermitCPU : WitnessCPU {
    PermitCPU():WitnessCPU("permit.text") {}
    Proposal invoke(const Delivery& d,const Binding& b) {
        static_assert(sizeof(Binding)==1092 && sizeof(Delivery)==92 && sizeof(Proposal)==104);
        ok(uc_mem_write(u,frame,&d,sizeof(d)));
        ok(uc_mem_write(u,config,&b,sizeof(b)));
        Proposal output{},host{};
        intention(&d,&host,&b);
        ok(uc_mem_write(u,answer,&output,sizeof(output)));
        put(UC_ARM_REG_R0,frame);put(UC_ARM_REG_R1,answer);put(UC_ARM_REG_R2,config);
        put(UC_ARM_REG_SP,stack);put(UC_ARM_REG_LR,done|1);
        costs={};
        ok(uc_emu_start(u,code|1,done,0,12000));
        unsigned pc,sp;
        ok(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        ok(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !costs.n || costs.invalid || costs.next==done)
            throw std::runtime_error("permit program did not return");
        ++costs.redirect;
        ok(uc_mem_read(u,answer,&output,sizeof(output)));
        if(std::memcmp(&host,&output,sizeof(host)))throw std::runtime_error("permit ABI");
        return output;
    }
};
