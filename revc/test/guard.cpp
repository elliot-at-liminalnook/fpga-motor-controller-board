#include "Vpulse_guard.h"
#include <iostream>
#include <cmath>
#include <cstdlib>
#include <algorithm>
#include <iomanip>
#define CHECK(condition) do { if(!(condition)) {std::cerr<<__LINE__<<" "<<#condition<<"\n"; std::exit(1);} } while(0)
struct Fixture {
    Vpulse_guard x;
    double now,period,forward;
    Fixture(double initial,double MHz,double drive):
        now(initial),period(1000./MHz),forward(1000./drive) {
        x.monitor_clk=0;
        x.reset_n=0; x.hard_ok=0; x.command=0;
        x.restart=1; x.proof_valid=0; x.forward_clk=0;
        for(int k=0;k<4;k++) tick();
        x.reset_n=1; x.hard_ok=1;
    }
    void tick(bool signal=true) {
        if(signal) x.forward_clk=std::fmod(now,2.*forward)<forward;
        x.monitor_clk=0;x.eval();x.monitor_clk=1;x.eval();
        now+=period;
    }
    void arm(){
        for(int k=0;k<80;++k){tick();CHECK(!x.allow);}
        CHECK(x.qualified);
        x.proof_valid=1;
        for(int k=0;k<80;++k){tick();CHECK(!x.allow);}
        x.restart=0; tick();CHECK(!x.allow);
        x.restart=1; tick();CHECK(x.allow);
    }
    void repeat(){
        x.command=0;
        for(int k=0;k<200;k++) { tick();CHECK(!x.allow); }
        CHECK(x.qualified);
        x.restart=0; tick();CHECK(!x.allow);
        x.restart=1; tick();CHECK(x.allow);
    }
};
int main(){
    double longest=0.,shortest=1000.,slowest=0.,fastest=1e6;
    int n=0,healthy=0,quick=0;
    for(double monitor:{45.6,48.,50.4}) for(double drive:{35.28,36.,36.72}) {
        for(int i=0;i<32;i++) {
            Fixture f(i*1.7,monitor,drive);
            auto& x=f.x;
            f.arm();
            for(int k=0;k<3;k++) {
                // Allow near-full duty and all-off gaps. Different axes.
                for(int j=0;j<std::ceil(1800.*f.forward/f.period);j++) {
                    x.command=7u|(56u<<6);
                    f.tick(); CHECK(x.allow);
                    ++healthy;
                }
                x.command=0;
                for(int j=0;j<28;++j) {f.tick(); CHECK(x.allow);}
            }
            bool held=x.forward_clk;
            double start=f.now;
            for(int k=0;k<28 && x.allow;k++) f.tick(false);
            CHECK(!x.allow && x.reason==1);
            double t=f.now-start;
            // One whole sampling interval covers the asynchronous launch.
            longest=std::max(t,longest); shortest=std::min(t,shortest);
            quick+=int(held);
            f.repeat();
            x.command=i%2?7:56<<6;
            start=f.now;
            for(int k=0;k<2700 && x.allow;k++) f.tick();
            CHECK(!x.allow && x.reason==(i%2?2:4));
            slowest=std::max(f.now-start,slowest); fastest=std::min(f.now-start,fastest);
            f.repeat();
            x.command=(1u|8u)<<((i%2)*6);
            for(int k=0;k<4;k++) f.tick();
            CHECK(!x.allow && x.reason==8);
            f.repeat();
            // Asynchronous override, no monitor or controller clock here.
            x.hard_ok=0; x.eval(); CHECK(!x.allow);
            x.hard_ok=1; x.eval(); CHECK(!x.allow);
            f.repeat();
            x.reset_n=0; x.eval(); CHECK(!x.allow);
            x.reset_n=1; x.eval(); CHECK(!x.allow);
            f.repeat();
            ++n;
        }
    }
    CHECK(quick>0 && quick<n && longest<450. && slowest<59000. && fastest>51000.);
    std::cout<<std::setprecision(12)<<"{\"sessions\":"<<n<<",\"frozen_high\":"<<quick
             <<",\"valid_samples\":"<<healthy<<",\"quick_min_ns\":"<<shortest
             <<",\"quick_max_ns\":"<<longest<<",\"vector_min_ns\":"<<fastest
             <<",\"vector_max_ns\":"<<slowest<<"}\n";
}
