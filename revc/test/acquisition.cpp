// Reference is a direct finite impulse response. No rolling sums or RTL constants.
#include "Vacquisition.h"
#include <array>
#include <cfenv>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>

Vacquisition dut;
static unsigned ticks=0, fir_tests=0, ties=0, turns=0, negatives=0;
[[noreturn]] static void fail(const char* test) {
    std::fprintf(stderr,"acquisition %s at %u ticks\n",test,ticks);
    std::exit(1);
}
#define CHECK(condition) do { if (!(condition)) fail(#condition); } while(0)

static void tick() {
    dut.clk=0; dut.eval();
    dut.clk=1; dut.eval(); ++ticks;
}
static void spin(int n) { for(int i=0;i<n;i++) tick(); }
static void reset() {
    dut.a=dut.b=dut.z=0; dut.stream=0; dut.reset=1;
    tick(); dut.reset=0;
    CHECK(!dut.sample_clk && !dut.current_ready && !dut.rotor_ready);
    CHECK(!dut.rail && !dut.illegal && !dut.index_error);
}
static void bit(bool x) {
    CHECK(!dut.sample_clk);
    dut.stream=x;
    tick();
    CHECK(dut.sample_clk);
    unsigned saved=dut.filtered;
    dut.stream=!x;
    tick();
    CHECK(saved==dut.filtered);
}
static void start() {
    reset();
    for(int i=0;i<9000;i++) {
        bit(i>=4500);
        CHECK(!dut.current_ready && !dut.rail && !dut.excess && dut.filtered==0);
    }
}
static constexpr int choose2(int n) {return n<2?0:n*(n-1)/2;}
static constexpr int h(int k) {
    return choose2(k+2)-3*choose2(k+2-128)+3*choose2(k+2-256)-choose2(k+2-384);
}
static void fir() {
    std::array<int,382> coeff{};
    int sum=0; double mean=0;
    for(int i=0;i<382;i++) {
        coeff[i]=h(i); sum+=coeff[i]; mean+=(i+2)*coeff[i];
        CHECK(h(i)==h(381-i));
    }
    CHECK(sum==128*128*128 && mean/sum==192.5);
    start();
    std::vector<int> in;
    unsigned s=661791u;
    for(int i=0;i<30000;i++) {
        s^=s<<13; s^=s>>17; s^=s<<5;
        in.push_back(int(s>>31)); bit(in.back());
        unsigned y=0;
        for(int j=0;j<382 && j<=i-2;j++) y+=coeff[j]*in[i-2-j];
        CHECK(y==dut.filtered); ++fir_tests;
        CHECK((i>=383)==bool(dut.current_ready));
        if(i<383) continue;
        double d=double(y)/sum;
        double shunt_V=(d-0.5)*0.128;
        double phase_A=-shunt_V/0.0005;
        double word=phase_A*(32768./80.);
        // Round independently, avoiding binary decimal-conversion error at ties.
        auto q=static_cast<int>(std::nearbyint(word));
        if(std::abs(std::abs(word-q)-.5)<1e-7) {
            q=static_cast<int>(std::nearbyint(std::round(word*2)/2)); ++ties;
        }
        CHECK(q==int16_t(dut.current));
    }
    CHECK(ties>1200);
}
static void density(int ones, int expected, bool excess) {
    start();
    int accumulator=0;
    for(int i=0;i<900;i++) {
        accumulator+=ones;
        bit(accumulator>=128);
        accumulator%=128;
        if(i>=383) {
            CHECK(int16_t(dut.current)==expected);
            CHECK(bool(dut.excess)==excess);
            CHECK(bool(dut.current_ready)==!excess);
        }
    }
}
static void invalid_stream(bool polarity) {
    start();
    for(int i=0;i<512;i++) bit(bool(i&1)==polarity);
    CHECK(dut.current_ready);
    for(int i=1;i<=96;i++) {
        bit(!polarity);
        CHECK(bool(dut.rail)==(i==96));
    }
    for(int i=0;i<1024;i++) bit(i%2);
    CHECK(!dut.current_ready && dut.rail); ++negatives;
    start();
    for(int i=0;i<512;i++) bit((i%128==0)^polarity);
    CHECK(!dut.current_ready && dut.rail && dut.excess); ++negatives;
}
static void set(int n, bool index=true) {
    constexpr int sequence[]={0,1,3,2};
    int state=sequence[n&3];
    dut.a=state>>1; dut.b=state&1; dut.z=index && ((n&4095)==0);
    spin(4);
}
static void rotor() {
    reset(); set(0,false); CHECK(!dut.aligned && !dut.rotor_ready);
    set(0); CHECK(dut.rotor_ready);
    for(int sign : {1,-1}) for(int i=1;i<=3*4096;i++) {
        int n=i*sign;
        set(n);
        CHECK(dut.rotor_ready);
        CHECK(dut.count==(n&4095));
        CHECK(dut.angle==uint16_t(n*7*16));
        if(i%4096==0) ++turns;
    }
    set(2); CHECK(dut.illegal && !dut.rotor_ready); ++negatives;
    set(3); set(4); CHECK(!dut.rotor_ready);
    reset(); set(0); set(1); set(0,false);
    CHECK(dut.index_error && !dut.rotor_ready); ++negatives;
    reset(); set(3); dut.z=1; spin(4);
    CHECK(dut.index_error && !dut.rotor_ready); ++negatives;
    reset(); set(0); set(1); dut.z=1; spin(4);
    CHECK(dut.index_error && !dut.rotor_ready); ++negatives;
}
int main(int argc,char** argv) {
    Verilated::commandArgs(argc,argv);
    std::fesetround(FE_TONEAREST);
    fir();
    density(49,12288,false); density(64,0,false); density(79,-12288,false);
    density(24,32767,true); density(104,-32767,true);
    density(25,31949,false); density(103,-31949,false);
    invalid_stream(false); invalid_stream(true);
    rotor();
    std::printf("{\"ticks\":%u,\"filter_samples\":%u,\"rounding_ties\":%u,"
                "\"full_turns\":%u,\"invalid_inputs_rejected\":%u}\n",
                ticks,fir_tests,ties,turns,negatives);
    dut.final();
}
