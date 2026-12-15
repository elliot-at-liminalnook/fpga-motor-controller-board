#pragma once
#include <unicorn/unicorn.h>
#include <cstdint>
#include <cstring>
#include <stdexcept>
#include <fstream>
#include <cmath>
#include <vector>
#include "watch.c"

// An isolated Armv6-M instruction replay. We count actual memory words
// and program-counter changes, then compare different cost assumptions.
struct WitnessCPU {
    static constexpr uint32_t code=0x10000,done=code+0x3ffc;
    static constexpr uint32_t config=0x20000000,frame=config+0x3000;
    static constexpr uint32_t history=config+0x4000,answer=config+0x5000,stack=config+0x8000;
    uc_engine* u=nullptr;
    uc_hook trace{},bus{};
    bool exact=true;
    struct Counts {
        unsigned n=0,words=0,redirect=0,literal=0;
        unsigned next=code;
        bool invalid=false;
        unsigned nominal() const {return n+words+2*redirect;}
        unsigned busy() const {return n+2*words+3*redirect;}
        unsigned extra() const {return busy()+n+literal;}
    };
    Counts costs{};
    void ok(uc_err e) {
        if(e)throw std::runtime_error(std::string("Armv6-M ")+uc_strerror(e));
    }
    static void instruction(uc_engine*,uint64_t pc,uint32_t size,void* user) {
        auto& x=static_cast<WitnessCPU*>(user)->costs;
        x.invalid|=pc<code || pc>=done || (size!=2 && size!=4);
        x.redirect+=pc!=x.next;
        x.next=unsigned(pc)+size;++x.n;
    }
    static void access(uc_engine*,uc_mem_type type,uint64_t addr,int size,int64_t,void* user) {
        auto& x=static_cast<WitnessCPU*>(user)->costs;
        bool literal=type==UC_MEM_READ && addr>=code && addr+size<done;
        x.invalid|=(!literal && (addr<config || addr+size>stack)) ||
                   (size!=1 && size!=2 && size!=4) || (addr&(size-1));
        ++x.words;x.literal+=literal;
    }
    explicit WitnessCPU(const char* binary="monitor.text") {
        static_assert(sizeof(Window)==176 && sizeof(MonitorState)==32 &&
                      sizeof(Decision)==32 && sizeof(Parameters)==8200);
        std::ifstream file(binary,std::ios::binary);
        std::vector<char> bytes{std::istreambuf_iterator<char>(file),{}};
        if(bytes.empty() || bytes.size()>done-code)throw std::runtime_error("wrong monitor size");
        ok(uc_open(UC_ARCH_ARM,uc_mode(UC_MODE_THUMB|UC_MODE_MCLASS),&u));
        ok(uc_ctl_set_cpu_model(u,UC_CPU_ARM_CORTEX_M0));
        ok(uc_mem_map(u,code,0x4000,UC_PROT_READ|UC_PROT_EXEC));
        ok(uc_mem_write(u,code,bytes.data(),bytes.size()));
        ok(uc_mem_map(u,config,stack-config,UC_PROT_READ|UC_PROT_WRITE));
        ok(uc_hook_add(u,&trace,UC_HOOK_CODE,(void*)instruction,this,code,done));
        ok(uc_hook_add(u,&bus,UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,(void*)access,this,1,0));
    }
    ~WitnessCPU(){if(u)uc_close(u);}
    WitnessCPU(const WitnessCPU&)=delete;
    WitnessCPU& operator=(const WitnessCPU&)=delete;
    void initialize(Parameters& p,double span,double scale) {
        p.span=std::lround(8.*span/scale);
        p.span55=exact?std::lround(55.*span/scale):0;
        for(unsigned j=0;j<4096;++j)p.sine[j]=short(std::lround(
                 16384.*std::sin((6.28318530717958647693/4096.)*j)));
        ok(uc_mem_write(u,config,&p,sizeof(p)));
    }
    void put(int reg,uint32_t word){ok(uc_reg_write(u,reg,&word));}
    Decision step(const Parameters& p,const Window& x,MonitorState& s) {
        Decision native{},result{};
        auto copy=s;
        observe(&p,&x,&copy,&native);
        ok(uc_mem_write(u,frame,&x,sizeof(x)));
        ok(uc_mem_write(u,history,&s,sizeof(s)));
        std::memset(&result,0xcc,sizeof(result));
        ok(uc_mem_write(u,answer,&result,sizeof(result)));
        put(UC_ARM_REG_R0,config);put(UC_ARM_REG_R1,frame);
        put(UC_ARM_REG_R2,history);put(UC_ARM_REG_R3,answer);
        put(UC_ARM_REG_SP,stack);put(UC_ARM_REG_LR,done|1);
        costs={};
        ok(uc_emu_start(u,code|1,done,0,12000));
        unsigned pc,sp;
        ok(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        ok(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !costs.n || costs.invalid || costs.next==done)
            throw std::runtime_error("observer did not return correctly");
        ++costs.redirect;
        ok(uc_mem_read(u,history,&s,sizeof(s)));
        ok(uc_mem_read(u,answer,&result,sizeof(result)));
        if(std::memcmp(&native,&result,sizeof(result)) || std::memcmp(&copy,&s,sizeof(s)))
            throw std::runtime_error("observer host and binary differ");
        return result;
    }
};
