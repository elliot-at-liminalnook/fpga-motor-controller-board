#pragma once
#include "execute.hpp"
#include <cstdint>
#include <stdexcept>

// The emulator executes instructions but does not specify their timing.
// Read a decoded table, then accumulate assumed costs at the actual PCs.
// Counters represent serial instruction costs and a bus contention trial.
struct TraceCost {
    struct Instruction {
        unsigned length=0,words=0,extra=0,refill=0,branch=0,fp=0;
    };
    struct Window {
        unsigned instructions=0,nominal=0,busy=0;
    };
    std::array<Instruction,8192> op{};
    Window count{};
    uc_hook hook{};
    unsigned expected=0;
    bool failed=false;
    static void visit(uc_engine*,uint64_t address,uint32_t size,void* user) {
        auto& c=*static_cast<TraceCost*>(user);
        uint32_t pc=uint32_t(address-Cortex::code);
        if(pc%2 || pc/2>=c.op.size()) {c.failed=true;return;}
        auto instruction=c.op[pc/2];
        if(!instruction.length || instruction.length!=size)c.failed=true;
        auto& how=c.count;
        const unsigned branches=instruction.refill+(c.expected && c.expected!=pc);
        ++how.instructions;
        how.nominal+=1+instruction.words+instruction.extra+2*branches;
        how.busy+=1+2*instruction.words+instruction.extra+3*branches+instruction.fp;
        c.expected=instruction.branch ? pc+instruction.length:0;
    }
    TraceCost(Cortex& core,const char* path) {
        std::ifstream text(path);
        unsigned address;
        Instruction i;
        while(text>>address>>i.length>>i.words>>i.extra>>i.refill>>i.branch>>i.fp) {
            if(address%2 || address/2>=op.size() || op[address/2].length ||
               (i.length!=2 && i.length!=4))throw std::logic_error("invalid decoded operation");
            op[address/2]=i;
        }
        if(!text.eof() || !op[0].length)throw std::logic_error("no decoded instructions");
        core.test(uc_hook_add(core.u,&hook,UC_HOOK_CODE,(void*)visit,this,core.code,core.done));
    }
    Window finish(unsigned n) {
        if(failed || !n || count.instructions!=n)throw std::logic_error("missing PC trace");
        if(expected) {
            count.nominal+=2;
            count.busy+=3;
        }
        Window result=count;
        count={};
        expected=0;
        return result;
    }
};
