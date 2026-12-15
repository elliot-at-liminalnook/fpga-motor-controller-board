#pragma once
#include "execute.hpp"
#include "edges.h"

// Load the arithmetic at the same emulated addresses in a private instance.
// The instruction count excludes acquisition, transport and context switches.
struct Collector: Cortex {
    explicit Collector(const char* path):Cortex(path) {
        static_assert(sizeof(FrameEdges)==208 && sizeof(EdgeHistory)==48 && sizeof(Estimate)==12);
    }

    template<class Packet,class State,class Reading>
    unsigned simulate(const Packet& input,State& state,Reading& result) {
        static_assert(sizeof(Packet)<4096 && sizeof(State)<4096 && sizeof(Reading)<4096);
        test(uc_mem_write(u,frame,&input,sizeof(input)));
        test(uc_mem_write(u,history,&state,sizeof(state)));
        // Poison the result before measuring each call, to expose partial writes.
        Reading invalid;
        std::memset(&invalid,0xff,sizeof(invalid));
        test(uc_mem_write(u,answer,&invalid,sizeof(invalid)));
        reg(UC_ARM_REG_R0,frame);reg(UC_ARM_REG_R1,history);reg(UC_ARM_REG_R2,answer);
        reg(UC_ARM_REG_SP,stack);reg(UC_ARM_REG_LR,done|1);
        instructions=0;
        test(uc_emu_start(u,code|1,done,0,16000));
        uint32_t pc,sp;
        test(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        test(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !instructions || instructions>=16000)
            throw std::runtime_error("unfinished edge capture");
        test(uc_mem_read(u,history,&state,sizeof(state)));
        test(uc_mem_read(u,answer,&result,sizeof(result)));
        return instructions;
    }

    unsigned read(const FrameEdges& input,EdgeHistory& state,Estimate& result) {
        EdgeHistory expected=state;
        Estimate wanted{};
        collect_edges(&expected,&input,&wanted);
        simulate(input,state,result);
        if(std::memcmp(&wanted,&result,sizeof(result)) ||
           std::memcmp(&expected,&state,sizeof(state)))
            throw std::runtime_error("capture differs between Thumb and host");
        return instructions;
    }
};
