#include "Vrepeat_clock.h"
#include <cstdlib>
#include <cstdio>
#include <algorithm>

static Vrepeat_clock chip;

[[noreturn]] void hit(const char* group,const char* name,int trial,int at) {
    std::fprintf(stderr,"%s %s/%d/%d\n",group,name,trial,at);
    std::exit(42);
}
static bool step(bool reset,bool high) {
    chip.forwarded=high;
    chip.reset=reset;
    chip.clk=0;chip.eval();chip.clk=1;chip.eval();
    return chip.qualified;
}
static void basic(unsigned mode,int n) {
    unsigned total=0;
    for(int i=0;i<6;i++)step(true,false);
    int change=128+n;
    for(int j=0;j<change+120;j++) {
        total+=j>=change?mode:7;
        bool ok=step(false,(total>>5)&1);
        if(j>=115 && j<change && !ok)hit("NORMAL","healthy",n,j);
        if(mode!=7 && j>=change+12 && ok)hit("HAZARD","fault",int(mode),j-change);
    }
}

static void corners(int size,int test,bool high) {
    for(int i=0;i<7;i++)step(true,false);
    // Compare the output to measured gaps in the input, including
    // synchronization delay and the exact point of requalification.
    bool raw=false,prior=false;
    int remaining=4,last=-1000,streak=0,b=0;
    for(int k=0;k<420;k++) {
        bool change=raw!=prior;
        int elapsed=k-last;
        bool valid=change?elapsed>=3 && elapsed<=6:elapsed<6;
        bool expected=streak>=16 && valid;
        if(change) {
            streak=(elapsed>=3 && elapsed<=6)?streak+1:0;
            last=k;
        } else if(elapsed>=6)streak=0;
        prior=raw;
        if(!--remaining) {
            raw=!raw;
            int width=test==0?4:test==1?3:test==2?6:3+((k+11*b)%4);
            remaining=b==17 || b==38 || b==6?size:width;
            ++b;
        }
        if(step(false,raw)!=expected)hit("BOUNDARY","interval",test*100+size,k);
    }
    for(int i=0;i<5;i++)if(step(true,high))hit("BOUNDARY","reset",size,i);
}

int main(int argc,char** argv) {
    if(argc!=2)return 23;
    chip.mutsel=std::atoi(argv[1]);
    basic(7,0);
    for(int i=0;i<32;i++)for(unsigned j:{0u,3u,16u})basic(j,i);
    for(int t=0;t<4;t++)for(int a=1;a<=12;a++)for(bool high:{false,true})corners(a,t,high);
    std::puts("pass");
}
