#pragma once
#include <unicorn/unicorn.h>
#include <array>
#include <stdexcept>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <fstream>
#include <vector>
#include "step.c"

// Execute one function from a relocatable arithmetic test. No emulator
// peripherals, target boot files, interrupt vectors or external devices.
struct Cortex {
    static constexpr uint32_t code=0x10000,done=code+0x3ffc;
    static constexpr uint32_t data=0x20000000,stack=data+0x8000;
    static constexpr uint32_t cfg=data,frame=data+0x3000,
                              history=data+0x4000,answer=data+0x5000;
    uc_engine* u=nullptr;
    uc_hook counter{};
    unsigned instructions=0;
    void test(uc_err err) const {
        if(err) throw std::runtime_error(std::string("ARM emulator ")+uc_strerror(err));
    }
    static void count(uc_engine*,uint64_t,uint32_t,void* p) {
        ++static_cast<Cortex*>(p)->instructions;
    }
    explicit Cortex(const char* path) {
        static_assert(sizeof(Settings)==8256 && sizeof(Measurements)==228);
        static_assert(sizeof(History)==40 && sizeof(Result)==36);
        std::ifstream source(path,std::ios::binary);
        std::vector<char> bytes{std::istreambuf_iterator<char>(source),{}};
        if(bytes.empty() || bytes.size()>done-code) throw std::logic_error("arithmetic size");
        test(uc_open(UC_ARCH_ARM,uc_mode(UC_MODE_THUMB|UC_MODE_MCLASS),&u));
        test(uc_ctl_set_cpu_model(u,UC_CPU_ARM_CORTEX_M4));
        test(uc_mem_map(u,code,0x4000,UC_PROT_READ|UC_PROT_EXEC));
        test(uc_mem_write(u,code,bytes.data(),bytes.size()));
        test(uc_mem_map(u,data,stack-data,UC_PROT_READ|UC_PROT_WRITE));
        test(uc_hook_add(u,&counter,UC_HOOK_CODE,(void*)count,this,code,done));
    }
    ~Cortex(){if(u)uc_close(u);}
    void reg(int regno,uint32_t word){test(uc_reg_write(u,regno,&word));}
    void setup(const Settings& s){
        test(uc_mem_write(u,cfg,&s,sizeof(s)));
    }
    unsigned run(const Measurements& input,History& state,Result& result) {
        test(uc_mem_write(u,frame,&input,sizeof(input)));
        test(uc_mem_write(u,history,&state,sizeof(state)));
        reg(UC_ARM_REG_R0,cfg);reg(UC_ARM_REG_R1,frame);
        reg(UC_ARM_REG_R2,history);reg(UC_ARM_REG_R3,answer);
        reg(UC_ARM_REG_SP,stack);reg(UC_ARM_REG_LR,done|1);
        instructions=0;
        test(uc_emu_start(u,code|1,done,0,16000));
        uint32_t pc,sp;
        test(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        test(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !instructions || instructions>=16000)
            throw std::runtime_error("unfinished simulated call");
        test(uc_mem_read(u,history,&state,sizeof(state)));
        test(uc_mem_read(u,answer,&result,sizeof(result)));
        return instructions;
    }
    unsigned compare(const Settings& s,const Measurements& input,History& state,Result& result) {
        // The same source on the host checks arithmetic and emulator
        // agreement. Only the emulated result is returned to the plant.
        History expected=state;
        Result wanted{};
        current_step(&s,&input,&expected,&wanted);
        unsigned n=run(input,state,result);
        if(std::memcmp(&wanted,&result,sizeof(result)) ||
           std::memcmp(&expected,&state,sizeof(state)))
           throw std::runtime_error("native and Thumb results disagree");
        return n;
    }
};
