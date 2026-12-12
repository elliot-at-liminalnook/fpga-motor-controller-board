#include "Vencoder_guard.h"
#include <cmath>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstdint>

Vencoder_guard g;
static constexpr int CPR = 8192;
static constexpr double Hz = 36e6;
// Differential Thevenin source. Each input has 4k to return. 20 ohm
// output resistance per leg is a test assumption. Solve each cable
// end with its bias, then the exact RC step between the two ends.
struct Receiver {
    double vc=0, least=100;
    int level=0;
    bool sample(int logic, double cm, double noise, double threshold) {
        const double rp=1/(1./20+1./2200+1./4000);
        const double rn=1/(1./20+2./4700+1./4000);
        const double vp=((2.5+cm+logic)/20+3.3/2200)*rp;
        const double vn=((2.5+cm-logic)/20+3.3/4700)*rn;
        const double r=120+rp+rn;
        const double i=(vp-vn-vc)/r;
        const double p=vp-rp*i+noise, n=vn+rn*i-noise;
        vc=vp-vn+(vc-vp+vn)*std::exp(-1/(Hz*r*10e-9));
        if(std::max(std::abs(p),std::abs(n))>7) std::abort();
        least=std::min(least,logic*(p-n));
        level=(p-n)>threshold;
        return level;
    }
};
void tick(int x) {
    g.a=x&1; g.b=(x>>1)&1; g.z=(x>>2)&1;
    g.clk=0; g.eval(); g.clk=1; g.eval();
}
void hold(int x,int n=16){while(n--) tick(x);}
void start(int x=0) {
    g.clear=0; g.rst=1; hold(x); g.rst=0; hold(x);
}
void check(bool ok, const char *s) {
    printf("%s %s (count %d, index %d, fault %d)\n",ok?"PASS":"FAIL",s,g.count,g.index_seen,g.fault);
    if(!ok) std::exit(1);
}
int ab(long p) {
    const int state[4]={0,1,3,2};
    return state[p&3];
}
void drive(double rpm, int dir, double cm, int start_at) {
    Receiver rx[3];
    int x=0;
    const double clkstep=Hz*60/(rpm*CPR);
    const int steps=CPR*2+331;
    start(ab(start_at));
    // 1 m propagation allowance 5 ns. Receiver skew and sample
    // phase shifts are imposed before quantizing to FPGA clocks.
    const double ns[3]={31,25,28};
    long position[3]={start_at,start_at,start_at};
    int when[3]={1,1,1}, changes[3]={};
    int last=ab(start_at);
    for (int t=0; t < int((steps+1)*clkstep)+16; ++t) {
        x=0;
        for(int j=0;j<3;j++) {
            if(t>=when[j]) {
                if(changes[j]<steps) {
                    changes[j]++;
                    position[j]+=dir;
                }
                // Fixed edge placement error of up to +/-0.24 count.
                double jitter=.24*std::sin((position[j]&8191)*2.17);
                when[j]=std::ceil((changes[j]+1+jitter)*clkstep+ns[j]*1e-9*Hz);
            }
            int level=j<2 ? (ab(position[j])>>j)&1 : ((position[j]&8191)<4);
            double noise=.15*std::sin(.77*t+1.3*j);
            if(rx[j].sample(level?1:-1,cm,noise,j==1?-.2:.2)) x|=1<<j;
        }
        tick(x);
        last=x;
    }
    hold(last);
    double least=std::min({rx[0].least,rx[1].least,rx[2].least});
    printf("  %.0f rpm direction %+d offset %d common shift %+.1f V minimum driven differential %.3f V\n",rpm,dir,start_at,cm,least);
    check(least>.2 && g.index_seen && !g.fault && g.count==((dir*steps)&8191),"two turns and 331 counts");
}
int main() {
    for(double rpm:{15660.,19040.,30000.}) for(int d:{-1,1}) for(double cm:{-1.5,1.5})
        drive(rpm,d,cm,d==1?73:4218);
    for(int dir:{-1,1}) {
        start();
        for(int i=1;i<=64;i++) hold(ab(dir*i),i%3?6:7);
        hold(0);
        check(!g.fault,"seventh clock breaks an otherwise fast train");
        for(int i=1;i<=4;i++) hold(ab(dir*i),6);
        hold(0);
        check(g.fault,"four transitions spaced six clocks latch");
        g.clear=1; tick(0); g.clear=0; hold(0);
        check(!g.fault,"clear also clears the burst history");
    }
    start(); hold(7,2); hold(0);
    check(!g.fault && !g.count && !g.index_seen,"two-clock disturbance on all inputs suppressed");
    hold(3); hold(0);
    check(g.fault && !g.count,"simultaneous A/B reversal latches");
    g.clear=1; tick(0); g.clear=0; tick(0);
    check(!g.fault,"explicit clear");
    for(int i=1;i<=8220;i++) hold(ab(i),10);
    check(g.fault,"missing index over a turn");
    start(4);
    for(int i=1;i<=24;i++) hold(ab(i)|4,10);
    check(g.fault,"index stuck high with motion");
    start(); hold(4); hold(0);
    for(int i=1;i<=256;i++) hold(ab(i),10);
    hold(4); hold(0);
    check(g.fault && g.count==256,"misplaced index cannot reset count");
    start();
    for(int i=0;i<3;i++) {
        for(int k=1;k<=3200;k++) hold(ab(k),10);
        for(int k=3199;k>=0;k--) hold(ab(k),10);
    }
    check(!g.fault && !g.count,"reversals away from index");
    start(7); hold(7,10000);
    check(!g.fault,"known limitation: stationary unplugged inputs look valid");
    start();
    for(int i=1;i<=40;i++) hold(ab(i),10);
    hold(7);
    check(g.fault,"cable loss producing an illegal state");
    start(1); hold(7);
    check(!g.fault,"known limitation: cable loss that looks like a legal step");
}
