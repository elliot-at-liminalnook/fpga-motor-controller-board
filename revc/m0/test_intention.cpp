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

int main() {
    std::ifstream stream("input.bin",std::ios::binary);
    if(!stream)throw std::runtime_error("stimulus");
    Binding b{};
    for(unsigned j=0;j<256;++j) {
        unsigned v=j;
        for(int k=0;k<8;++k)v=(v>>1)^((0u-(v&1u))&0xedb88320u);
        b.table[j]=v;
    }
    PermitCPU cpu;
    while(stream.peek()!=EOF) {
        Delivery d{};
        if(!stream.read(reinterpret_cast<char*>(&b),offsetof(Binding,table)) ||
           !stream.read(reinterpret_cast<char*>(&d),sizeof(d)))throw std::runtime_error("test length");
        auto r=cpu.invoke(d,b);
        auto c=cpu.costs;
        std::cout<<r.ready<<" "<<r.reject<<" "<<c.n<<" "<<c.words<<" "<<c.literal<<" "<<c.redirect
                 <<" "<<c.nominal()<<" "<<c.busy()<<" "<<c.extra();
        for(int v:r.next)std::cout<<" "<<v;
        for(int v:r.row)std::cout<<" "<<v;
        std::cout<<"\n";
    }
}
