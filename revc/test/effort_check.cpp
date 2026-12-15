#include "Veffort_check.h"
#include "../plant/trim.hpp"
#include <iostream>
#include <cstdint>
#include <cmath>
#include <array>

static void check(bool ok,const char* why) {
    if(!ok)throw std::logic_error(why);
}

struct Verify {
    Veffort_check g;
    unsigned inspected=0,accepted=0,violations=0;
    void step() {
        g.clk=0;g.eval();g.clk=1;g.eval();
    }
    void begin() {
        g.reset=1;g.inspect=0;g.fresh=1;g.allowed=1;
        g.target_id=7;g.command_id=7;
        step();
        check(!g.latched && !g.accept,"reset");
        g.reset=0;g.inspect=1;g.clk=0;g.eval();
    }
    bool present(int base,int proposal,unsigned profile,int cap) {
        g.target=uint16_t(base);g.command=uint16_t(proposal);
        g.profile=profile;g.limit_word=uint16_t(cap);g.eval();
        ++inspected;
        // Reference written with division and signed ranges.
        int lim=std::min(cap,int(10ll*std::abs(base)/(7+profile)));
        bool good=profile<3 && cap>=1 && cap<=32767 && std::abs(base)<=cap &&
            (base<0 ? (proposal>=-lim && proposal<=0) : (proposal>=0 && proposal<=lim));
        check(good==bool(g.accept) && good!=bool(g.invalid),"signed profile");
        if(good)++accepted;else ++violations;
        return good;
    }
};

int main() {
    Verify v;
    v.begin();
    std::cout<<"profile,cap,base_words,upper_cases,naive_stop,fixed_stop,maximum_cut,maximum_error_numerator\n";
    for(int profile=0;profile<3;++profile) {
        int cap=profile ? 24576:20480;
        int multiplier=7+profile;
        unsigned wrong=0,failed=0;
        int cut=0,error=0;
        for(int cmd=-cap;cmd<=cap;++cmd) {
            // A real-valued target at the largest permitted correction
            // rounds differently from the proposed integer command.
            int base=std::nearbyint(double(cmd*multiplier)/10.);
            if(!v.present(base,cmd,profile,cap))++wrong;
            int corrected=trim::encode(base,cmd,multiplier,cap);
            if(!v.present(base,corrected,profile,cap))++failed;
            cut=std::max(cut,std::abs(cmd-corrected));
            error=std::max(error,std::abs(10*base-multiplier*corrected));
        }
        check(wrong && !failed && cut==1,"quantized envelope");
        std::cout<<profile<<","<<cap<<",65536,"<<2*cap+1<<","<<wrong<<","<<failed
                 <<","<<cut<<","<<error<<"\n";
        for(int base=-32768;base<=32767;++base) {
            int sign=base<0 ? -1:1;
            int edge=std::min(cap,int(std::abs(base)*10/multiplier));
            for(int x:{0,-sign,sign,edge*sign,(edge+1)*sign,-32768,32767,-cap,cap})
                v.present(base,x,profile,cap);
        }
    }
    v.present(1,0,3,24576);
    v.present(0,0,0,0);
    v.present(-32768,-32768,0,32768);
    for(int key=0;key<6;++key) {
        v.begin();v.present(90,100,2,24576);
        if(key==0)v.g.allowed=0;
        if(key==1)v.g.fresh=0;
        if(key==2)v.g.command_id=6;
        if(key==3)v.g.command=101;
        if(key==4)v.g.command=uint16_t(-1);
        if(key==5)v.g.profile=3;
        v.g.eval();
        check(v.g.invalid && !v.g.accept,"veto late");
        v.step();
        check(v.g.latched,"veto missed");
        v.g.allowed=1;v.g.fresh=1;v.g.command_id=7;v.g.command=0;v.g.profile=2;
        v.step();
        check(!v.g.accept && !v.g.invalid && v.g.latched,"veto cleared");
    }
    std::cout<<"count "<<v.inspected<<" "<<v.accepted<<" "<<v.violations<<"\n";
}
