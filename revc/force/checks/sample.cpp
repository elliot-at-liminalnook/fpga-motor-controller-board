// Verify every divider input and use unrelated integer numerators and
// explicit error schedules to challenge the six-sample receiver.
#include "Vsample_top.h"
#include <iostream>
#include <stdexcept>
#include <array>
#include <cmath>
#include <cstdint>
#include <algorithm>

namespace {
void need(bool ok,const char* msg) {if(!ok)throw std::logic_error(msg);}
using Row=std::array<int,5>;
using Batch=std::array<Row,6>;
Batch constant(int offset=0) {
    Batch x;
    for(auto& r:x)r.fill(2048+offset);
    return x;
}
void assign(Batch& x,int phase,int total) {
    int rest=total;
    for(int j=0;j<6;j++) {
        const int section=rest/(6-j);
        x[j][phase]=2048+section;
        rest-=section;
    }
    need(!rest,"bad test distribution");
}

struct Rig {
    Vsample_top m;
    int accept=0,overscale=0,sticky=0,timing=0,witness=0,rails=0;
    void tick() {
        m.clk=0;m.eval();m.clk=1;m.eval();
        need(!(m.ready && m.fault),"fault marked good");
    }
    void idle() {
        m.locked=m.strobe=0;
        tick();
    }
    void clear() {
        m.rst=1;
        idle();idle();
        m.rst=0;
        need(!m.fault && !m.ready,"reset did not clear");
    }
    void set(const Row& row) {
        m.sample_u=row[0];
        m.sample_v=row[1];
        m.sample_w=row[2];
        m.second_u=row[3];
        m.second_v=row[4];
    }
    void sticky_test() {
        const int trip=m.fault;
        need(trip!=0,"no trip");
        const Row zero{2048,2048,2048,2048,2048};
        for(int i=0;i<90;i++) {
            m.strobe=(i%30)<6;
            m.slot=i%30;
            set(zero);
            tick();
            need(m.fault==trip && !m.ready,"self-restart");
        }
        sticky++;
        clear();
    }

    // Number of clocks from first word through ready inclusive.
    int send(const Batch& values,int turn,int inj=-1,int when=-1) {
        Row totals{};
        m.angle=turn;
        for(int j=0;j<=26;j++) {
            m.slot=j%6;
            m.strobe=j<6;
            m.locked=0;
            if(j<6) {
                set(values[j]);
                for(int i=0;i<5;i++)totals[i]+=values[j][i]-2048;
            }
            if(j==when) {
                if(inj==0)m.strobe=0;
                if(inj==1)m.slot=(j+1)%6;
                if(inj==2)m.locked=1;
                if(inj==3)m.strobe=1;
            }
            tick();
            if(m.fault)return m.fault;
            need(bool(m.ready)==(j==26),"wrong valid instant");
        }
        int a=totals[0],b=totals[1],c=totals[2];
        double u=m.center ? a-(a+b+c)/3. : double(a);
        need(std::lround(u*(m.physical?22.:20.)/6.)==int16_t(m.word_u),"wrong first phase");
        need(std::lround(b*(m.physical?22.:20.)/6.)==int16_t(m.word_v),"wrong second phase");
        need(std::lround(c*(m.physical?22.:20.)/6.)==int16_t(m.word_w),"wrong third phase");
        need(m.turn_out==uint16_t(turn+(m.nearest?32:0)),"wrong nearest angle");
        idle();
        need(!m.ready && !m.fault,"unexpected persistent valid");
        return 0;
    }
    void arithmetic() {
        clear();
        for(int i=-65536;i<65536;i++) {
            int expected=std::lround(i*(m.physical?11.L:10.L)/9.L);
            bool reject=expected<-32768 || expected>32767;
            m.numerator=i&131071;
            m.load=1;m.advance=0;
            tick();
            need(bool(m.large_word)==reject,"scale bound");
            m.load=0;m.advance=1;
            for(int n=0;n<20;n++)tick();
            if(reject)overscale++;
            else {
                need(int16_t(m.result)==expected,"divider disagreement");
                accept++;
            }
        }
        m.advance=0;
    }
    void angles() {
        clear();
        uint32_t state=52738659;
        for(int turn=0;turn<65536;turn++) {
            m.center=turn%3!=0;
            m.nearest=1;
            Batch x{};
            for(auto& r:x) {
                state=1664525u*state+1013904223u;
                int a=(state>>16)%1401-700;
                state=1664525u*state+1013904223u;
                int b=(state>>16)%1401-700;
                int off=2048+(state%17)-8;
                r={a+off,b+off,-a-b+off,a+off,b+off};
            }
            need(send(x,turn)==0,"false valid-window trip");
        }
        m.nearest=0;
        need(send(constant(),65527)==0,"floor angle");
    }
    void misuse() {
        clear();
        m.center=1;m.nearest=1;
        int i=0;
        for(int kind=0;kind<4;kind++)for(int j=0;j<27;j++) {
            if(kind<2 && j>=6)continue;
            if((kind==3 && j<6) || (!j && !kind))continue;
            need(send(constant(),0,kind,j)==1,"missed slot fault");
            timing++;sticky_test();
        }
        for(int k=0;k<6;k++)for(int col=0;col<5;col++)
            for(int extreme:{0,4095}) {
                auto x=constant();
                x[k][col]=extreme;
                need(send(x,0)==2,"missed rail");
                rails++;sticky_test();
            }
        // A full buffer that never arrives cannot raise a slot fault.
        for(i=0;i<1800;i++)idle();
        need(!m.ready && !m.fault,"unrequested data");
    }
    void raw() {
        for(int j:{0,1})for(int sign:{-1,1}) {
            int lo=m.physical?89:98,hi=m.physical?357:393;
            for(int value:{lo,lo+1,hi,hi+1}) {
                clear();
                auto x=constant();
                assign(x,j,sign*value);
                assign(x,2,-sign*value);
                if(value<=hi) {
                    need(!send(x,0),"early raw witness trip");
                    if(value>lo) {
                        need(!send(constant(),0) && !send(x,0),"pending not cleared");
                        need(send(x,0)==8,"missed delayed witness trip");
                        sticky_test();
                    } else need(!send(x,0),"low offset");
                } else {
                    need(send(x,0)==4,"missed immediate witness trip");
                    sticky_test();
                }
                witness++;
            }
        }
        for(int sign:{-1,1}) {
            clear();
            int maxsafe=m.physical?10:11;
            need(!send(constant(sign*maxsafe),0) && !send(constant(sign*maxsafe),0),"permitted phase sum");
            need(!send(constant(sign*(maxsafe+1)),0) && send(constant(sign*(maxsafe+1)),0)==8,
                 "shared fault hidden by centering");
            sticky_test();
            auto x=constant();
            assign(x,0,sign*10000);
            assign(x,3,sign*10000);
            assign(x,2,-sign*10000);
            need(send(x,0)==16,"out of representable range");
            sticky_test();
        }
    }
};
}

int main(){
    Rig t;
    for(int p:{0,1}) {
        t.m.physical=p;
        t.arithmetic();
        t.angles();
        t.misuse();
        t.raw();
    }
    t.m.final();
    std::cout<<"{\"values\":"<<t.accept<<",\"out_of_range\":"<<t.overscale
        <<",\"angles\":131072,\"rails\":"<<t.rails<<",\"timing\":"<<t.timing
        <<",\"witness\":"<<t.witness<<",\"sticky\":"<<t.sticky<<"}\n";
}
