// Observe external gate commands of the existing Revision C carrier.
#include "Vframe_pwm.h"
#include <iostream>
#include <stdexcept>
#include <array>
#include <algorithm>

namespace {
constexpr int groups=3, ticks=1800/groups;
void need(bool ok) {if(!ok) throw std::logic_error("invalid digital observation");}
using Phase=std::array<int,3>;

struct Gate {
    Vframe_pwm m;
    void clock() {
        m.clk=0; m.eval();
        m.clk=1; m.eval();
        need((m.inh&m.inl)==0);
    }
    void demand(int i) {
        m.cmp_a=i;
        m.cmp_b=900-i;
        m.cmp_c=(i*13+179)%901;
    }
    void reset() {
        m.run=0;m.rst=1;
        m.cmp_a=m.cmp_b=m.cmp_c=450;
        for(int i=0;i<4;i++)clock();
        m.rst=0; m.run=1;
        for(int i=0;i<3*ticks;i++) {
            if(i==3*ticks-7)demand(0);
            clock();
        }
        need(m.valley);
    }
    void record(int i,int n) {
        need(m.valley);
        Phase high{},low{},last{},where{};
        std::array<std::array<int,4>,3> edge{};
        for(int t=0;t<ticks;t++) {
            need((t==0)==bool(m.valley));
            need((t==ticks/2)==bool(m.sample));
            for(unsigned k=0;k<3;++k){
                int h=(m.inh>>k)&1, l=(m.inl>>k)&1;
                high[k]+=h;low[k]+=l;
                const int state=h-l;
                if(t && state!=last[k]) {
                    need(where[k]<4);
                    edge[k][where[k]++]=t;
                }
                last[k]=state;
                if(!t || t==ticks-1) need(state==1);
            }
            // Change the request after it has been latched and consumed.
            if(t==ticks-7 && n==groups-1)demand((i+1)%901);
            clock();
        }
        for(int k=0;k<3;k++) {
            need(where[k]==4);
            std::cout<<i<<' '<<n<<' '<<k<<' '<<high[k]<<' '<<low[k];
            for(int t:edge[k]) std::cout<<' '<<t;
            std::cout<<'\n';
        }
    }
    void removal(int t) {
        reset();
        demand(450);
        for(int u=0;u<t;++u)clock();
        m.run=0;
        m.eval();
        need(!m.inh && !m.inl);
        for(int u=0;u<2*ticks;++u){clock();need(!m.inh && !m.inl);}
    }
};
}

int main() {
    Gate g;
    g.reset();
    for(int j=0;j<=900;++j)
        for(int i=0;i<groups;++i)g.record(j,i);
    for(int t=0;t<ticks;++t)g.removal(t);
    g.m.final();
}
