// Execute arithmetic-only code on the local Unicorn processor model.
// No boot vector, memory-mapped devices, external endpoints or I/O driver.
#include <unicorn/unicorn.h>
#include <cstdint>
#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <algorithm>

namespace {
void expect(bool ok,const char *text) {
    if(!ok)throw std::runtime_error(text);
}
void status(uc_err result) {
    if(result!=UC_ERR_OK)throw std::runtime_error(uc_strerror(result));
}

struct Target {
    static constexpr uint32_t address=0x10000,limit=65536,stop=address+limit-4;
    static constexpr uint32_t data=0x20000000,block=32768,stack=data+block*5;
    uc_engine *cpu=nullptr;
    uc_hook observer{};
    static constexpr unsigned maxops=50000;
    std::array<uint16_t,maxops> pc{};
    unsigned used=0;
    bool invalid=false;
    static void count(uc_engine *,uint64_t where,uint32_t size,void *user) {
        auto &core=*static_cast<Target*>(user);
        if(core.used>=maxops || where<address || where>=stop || where%2 ||
                     (size!=2 && size!=4)) {
            core.invalid=true;return;
        }
        // Halfword address, high bit flags a four-byte Thumb instruction.
        core.pc[core.used++]=uint16_t((where-address)/2+(size==4?32768:0));
    }
    Target() {
        std::ifstream src("program.text",std::ios::binary);
        std::vector<char> code{std::istreambuf_iterator<char>(src),{}};
        expect(code.size()>4 && code.size()<=limit-4,"arithmetic size");
        status(uc_open(UC_ARCH_ARM,uc_mode(UC_MODE_THUMB|UC_MODE_MCLASS),&cpu));
#ifdef TARGET_HIGH
        status(uc_ctl_set_cpu_model(cpu,UC_CPU_ARM_CORTEX_M7));
#else
        status(uc_ctl_set_cpu_model(cpu,UC_CPU_ARM_CORTEX_M4));
#endif
        status(uc_mem_map(cpu,address,limit,UC_PROT_READ|UC_PROT_EXEC));
        status(uc_mem_write(cpu,address,code.data(),code.size()));
        status(uc_mem_map(cpu,data,block*2,UC_PROT_READ));
        status(uc_mem_map(cpu,data+block*2,block*3,UC_PROT_READ|UC_PROT_WRITE));
        status(uc_hook_add(cpu,&observer,UC_HOOK_CODE,(void*)count,this,address,stop));
    }
    ~Target(){if(cpu)uc_close(cpu);}
    void reg(int r,uint32_t value) {status(uc_reg_write(cpu,r,&value));}
    uint32_t get(int r) {
        uint32_t value;
        status(uc_reg_read(cpu,r,&value));return value;
    }
    void invoke() {
        used=0;
        reg(UC_ARM_REG_SP,stack);reg(UC_ARM_REG_LR,stop|1u);
        for(int i=0;i<4;++i)reg(UC_ARM_REG_R0+i,data+block*i);
        status(uc_emu_start(cpu,address|1u,stop,0,maxops));
        expect(!invalid && used>0 && used<maxops && get(UC_ARM_REG_PC)==stop &&
               get(UC_ARM_REG_SP)==stack,"incomplete call or trace");
    }
};
}

int main() {
    try {
        Target core;
        std::ifstream f("calls.dat",std::ios::binary);
        std::ofstream g("counts.dat",std::ios::binary);
        std::array<uint32_t,6> header{};
        f.read(reinterpret_cast<char*>(header.data()),sizeof(header));
        expect(f.good() && header[0]==0x414d3445 && header[1]<=500000 && header[1]>0,
               "record framing");
        for(int j=2;j<6;j++)expect(header[j] && header[j]<=Target::block,"record size");
        std::array<char,Target::block> expected{},result{};
        for(unsigned i=0;i<header[1];i++) {
            for(int j=0;j<4;j++) {
                f.read(expected.data(),header[2+j]); // image, frame, initial state, initial output
                expect(f.good(),"short input");
                status(uc_mem_write(core.cpu,Target::data+Target::block*j,expected.data(),header[2+j]));
            }
            core.invoke();
            for(int j=2;j<4;j++) {
                f.read(expected.data(),header[2+j]);
                expect(f.good(),"short expected record");
                status(uc_mem_read(core.cpu,Target::data+Target::block*j,result.data(),header[2+j]));
                auto mismatch=std::mismatch(result.begin(),result.begin()+header[2+j],expected.begin());
                if(mismatch.first!=result.begin()+header[2+j]) {
                    std::cerr<<"call "<<i<<" block "<<j<<" offset "<<(mismatch.first-result.begin())
                             <<" result "<<int(*mismatch.first)<<" expected "<<int(*mismatch.second)<<"\n";
                    throw std::runtime_error("Thumb and native arithmetic disagree");
                }
            }
            g.write(reinterpret_cast<char*>(&core.used),4);
            g.write(reinterpret_cast<char*>(core.pc.data()),core.used*2);
            expect(g.good(),"output missing");
        }
        expect(f.peek()==std::char_traits<char>::eof(),"excess data");
        g.close();expect(g.good(),"incomplete write");
        std::cout<<header[1]<<" complete and bit-identical\n";
    } catch(const std::exception &e) {
        std::cerr<<e.what()<<"\n";return 2;
    }
}
