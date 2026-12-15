#pragma once
#include "processor.hpp"
#include "decode.c"
#include "reduce.c"
#include <array>
#include <fstream>

struct Decoder : WitnessCPU {
    Checksum cfg{};
    unsigned poly=0x3d65;
    Decoder():WitnessCPU("receive.text") {}
    void begin(unsigned key) {
        // Native table used only by the receiver. The transmitter gets
        // an independently generated table in its settings block.
        for(unsigned k=0;k<256;++k) {
            unsigned c=k<<8;
            for(unsigned b=0;b<8;++b)
                c=((c<<1)^((c&32768u)?poly:0))&65535u;
            cfg.table[k]=static_cast<unsigned short>(c);
        }
        cfg.session=key;
        ok(uc_mem_write(u,config,&cfg,sizeof(cfg)));
    }
    Received check(const Transfer& x) {
        static_assert(sizeof(Received)==12 && sizeof(Transfer)==28 && sizeof(Checksum)==524);
        Received native{},result{};
        receive(&cfg,&x,&native);
        std::memset(&result,0xef,sizeof(result));
        ok(uc_mem_write(u,frame,&x,sizeof(x)));
        ok(uc_mem_write(u,answer,&result,sizeof(result)));
        put(UC_ARM_REG_R0,config);put(UC_ARM_REG_R1,frame);
        put(UC_ARM_REG_R2,answer);
        put(UC_ARM_REG_SP,stack);put(UC_ARM_REG_LR,done|1);
        costs={};
        ok(uc_emu_start(u,code|1,done,0,5000));
        unsigned pc,sp;
        ok(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        ok(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !costs.n || costs.invalid || costs.next==done)
            throw std::runtime_error("receiver did not return");
        ++costs.redirect;
        ok(uc_mem_read(u,answer,&result,sizeof(result)));
        if(std::memcmp(&native,&result,sizeof(result)))
            throw std::runtime_error("native receiver mismatch");
        return result;
    }
};

struct TimedCPU : WitnessCPU {
    uc_hook loads{};
    Counts latest{};
    TimedCPU() {
        const uint32_t start=frame+offsetof(Window,adc);
        ok(uc_hook_add(u,&loads,UC_HOOK_MEM_READ,(void*)reading,this,start,start+149));
    }
    static void reading(uc_engine*,uc_mem_type,uint64_t,int,int64_t,void* user) {
        auto& c=*static_cast<TimedCPU*>(user);
        c.latest=c.costs;
    }
};

struct SumsCPU: WitnessCPU {
    SumsCPU():WitnessCPU("reduce.text") {}
    Reduction measure(const Bank& x) {
        static_assert(sizeof(Bank)==160 && sizeof(Reduction)==20);
        Reduction expected{x.cycle,unsigned(x.flags!=3u),0,0,0};
        for(unsigned j=0;j<25;++j) {
            expected.a+=x.adc[2*j];
            expected.b+=x.adc[2*j+1];
            expected.zero+=x.adc[50+j];
        }
        for(auto v:x.adc)expected.bad|=unsigned(!v || v>=4095);
        Reduction result{};
        ok(uc_mem_write(u,frame,&x,sizeof(x)));
        ok(uc_mem_write(u,answer,&result,sizeof(result)));
        put(UC_ARM_REG_R0,frame);put(UC_ARM_REG_R1,answer);
        put(UC_ARM_REG_SP,stack);put(UC_ARM_REG_LR,done|1);
        costs={};
        ok(uc_emu_start(u,code|1,done,0,5000));
        unsigned pc,sp;
        ok(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        ok(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !costs.n || costs.invalid || costs.next==done)
            throw std::runtime_error("incomplete local measurement");
        ++costs.redirect;
        ok(uc_mem_read(u,answer,&result,sizeof(result)));
        require(result.cycle==expected.cycle && bool(result.bad)==bool(expected.bad),
                "status or identity differs");
        if(!expected.bad)require(!std::memcmp(&expected,&result,sizeof(result)),
                                  "different current sums");
        return result;
    }
};

inline Decision consume(TimedCPU& cpu,const Parameters& c,const Window& in,
                        const Reduction& sums,MonitorState& history) {
    struct Complete { Window packet; Reduction totals; };
    static_assert(sizeof(Complete)==196 && offsetof(Complete,totals)==176);
    // The native reference reads the original samples. The emulated
    // second stage receives only the summaries in the appended block.
    Window reference=in;
    if(sums.cycle!=in.seq || sums.bad || sums.a>25*4094u || sums.b>25*4094u ||
       sums.zero>25*4094u || sums.a<25 || sums.b<25 || sums.zero<25)
        reference.flags=0;
    MonitorState before=history;
    Decision expected{},received{};
    observe(&c,&reference,&before,&expected);
    Complete payload{in,sums};
    std::fill_n(payload.packet.adc,75,0xffff);
    cpu.ok(uc_mem_write(cpu.u,cpu.frame,&payload,sizeof(payload)));
    cpu.ok(uc_mem_write(cpu.u,cpu.history,&history,sizeof(history)));
    cpu.ok(uc_mem_write(cpu.u,cpu.answer,&received,sizeof(received)));
    cpu.put(UC_ARM_REG_R0,cpu.config);cpu.put(UC_ARM_REG_R1,cpu.frame);
    cpu.put(UC_ARM_REG_R2,cpu.history);cpu.put(UC_ARM_REG_R3,cpu.answer);
    cpu.put(UC_ARM_REG_SP,cpu.stack);cpu.put(UC_ARM_REG_LR,cpu.done|1);
    cpu.costs={};
    cpu.ok(uc_emu_start(cpu.u,cpu.code|1,cpu.done,0,8000));
    unsigned pc,sp;
    cpu.ok(uc_reg_read(cpu.u,UC_ARM_REG_PC,&pc));
    cpu.ok(uc_reg_read(cpu.u,UC_ARM_REG_SP,&sp));
    if(pc!=cpu.done || sp!=cpu.stack || cpu.costs.invalid || !cpu.costs.n || cpu.latest.n)
        throw std::runtime_error("invalid second stage or reread raw samples");
    ++cpu.costs.redirect;
    cpu.ok(uc_mem_read(cpu.u,cpu.history,&history,sizeof(history)));
    cpu.ok(uc_mem_read(cpu.u,cpu.answer,&received,sizeof(received)));
    require(!std::memcmp(&history,&before,sizeof(before)) &&
            !std::memcmp(&received,&expected,sizeof(expected)),"staged result mismatch");
    return received;
}
