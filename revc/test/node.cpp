#include "Vmachine.h"
#include "../plant/carrier.hpp"
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace bench;
#define CHECK(condition) do{if (!(condition)) error(#condition,__LINE__);}while(0)
struct Test {
    Vmachine m;
    Carrier board;
    unsigned t=0,samples=0,scan_words=0,negative=0,mask=0,scans=0;
    unsigned first_gate=0,min_gap=10000,age[12]{},prev_grant=0,request_at=0;
    unsigned last_write=0;
    int16_t target_a=4096, target_b=-2048;
    [[noreturn]] void error(const char* what,int n) {
        std::fprintf(stderr,"node line %d, %s t=%u phase=%u state=%u closed=%d/%d "
           "proved=%d/%d wait=%d req=%d granted=%d pair_fault=%d live=%u feedback=%u "
           "lease=%u frames=%d index=%d gates=%x scans=%u\n",n,what,t,m.epoch,m.stage,
           board.A_CLOSED,board.B_CLOSED,board.A_PROVED,board.B_PROVED,board.WAITING,
           board.ARM_REQ,board.GRANTED,m.pair_fault,m.live,m.feedback_ok,m.lease,
           m.frame_error,m.index_error,board.gates,scan_words);
        std::exit(1);
    }
    void tick(unsigned writes=0) {
        m.pin_in=board.inputs();
        m.command=pack(target_a,target_b);
        m.command_write=writes;
        if(writes&1) last_write=t;
        m.clk=0; m.eval(); m.clk=1; m.eval();
        board.step(m.pin_out);
        ++t;
        if (m.sample) ++samples;
        CHECK(!m.sample || m.epoch==900);
        if (m.scan_ready) {
            CHECK(m.diag==board.last_scan);
            scan_words++;
        }
        if (board.ARM_REQ && !request_at) request_at=t;
        if (board.GRANTED && !prev_grant) prev_grant=t;
        if (board.gates && !first_gate) first_gate=t;
        CHECK(!board.gates || board.GRANTED);
        CHECK(!(board.A_REL_CMD || board.B_REL_CMD));
        unsigned previous[12];
        std::copy(age,age+12,previous);
        for(unsigned i=0;i<12;i++) {
            unsigned j=i%6<3?i+3:i-3;
            if(board.gates&(1<<i)) {
                CHECK(!(board.gates&(1<<j)));
                CHECK(previous[j]>=24);
                min_gap=std::min(min_gap,previous[j]);
                age[i]=0; mask|=1<<i;
            } else ++age[i];
        }
    }
    void span(unsigned us, unsigned each=0) {
        for(unsigned i=0;i<us*36;i++) tick(i%18000==0 ? each : 0);
    }
    void acquire() {
        m.reset=1; m.selected=3; tick(); tick(); m.reset=0;
        board.substitute_scan=true;
        for(int i=0;i<40;i++) {
            board.force_scan=1ULL<<i;
            unsigned expected=scan_words+1;
            while(scan_words<expected) { tick(0); CHECK(t<76000); }
            CHECK(m.diag==(1ULL<<i)); ++scans;
        }
        board.substitute_scan=false;
        CHECK(m.feedback_ok==3);
        // Even repeatedly written stale commands may not survive a restart.
        span(3500,3); CHECK(board.A_PROVED && board.B_PROVED && !m.live);
        board.close=3; span(200,3); CHECK(board.BOTH_OK);
        board.key=3; span(2500,3);
        CHECK(board.A_TOKEN && board.B_TOKEN && !board.ARM_REQ);
        board.key=0; span(6500);
        CHECK(board.GRANTED && m.stage==2 && !m.live && !m.lease && !mask); ++negative;
    }
    void exercise() {
        acquire();
        // Six distinct densities. All three wires carry balanced ideal currents.
        int amps[]={6,-4,-2,-12,8,4};
        for(unsigned i=0;i<6;i++) board.sensor_mv[i]=-.5*amps[i];
        span(250,3);
        CHECK(m.live==3 && mask==4095 && m.stage==6);
        CHECK(first_gate>prev_grant && prev_grant>request_at);
        CHECK(int16_t(observed(m,4))==target_a && int16_t(observed(m,9))==target_b);
        for(unsigned i=0;i<6;i++)
            CHECK(int16_t(observed(m,5*(i/3)+i%3))==amp_word(amps[i]));
        // Move both rotor encoders one Gray step at a time, with joint return.
        for (int i=0;i<480;i++) {
            double x=i*2*pi/4096.;
            board.enc[0].position(x,x/8.);
            board.enc[1].position(-x,-x/8.);
            for(int k=0;k<200;k++) tick((k==0 && i%20==0)?3:0);
        }
        span(150,3);
        CHECK(m.feedback_ok==3 && m.live==3);
        CHECK(observed(m,3)==uint16_t(479*112));
        CHECK(observed(m,8)==uint16_t(-479*112));
        CHECK(uint16_t(m.pos)==board.enc[0].joint && (m.pos>>16)==board.enc[1].joint);
        board.enc[1].bad_crc=true;
        span(150,3);
        CHECK(m.frame_error==2 && m.live==1 && !(board.gates&0xfc0)); ++negative;
        board.enc[1].bad_crc=false;
        span(150,3);
        CHECK(m.live==1 && m.feedback_ok==1 && board.GRANTED); ++negative;
        while(m.live && t-last_write<181000) tick();
        CHECK(!m.live && !board.gates && t-last_write==180002); ++negative;
        span(400,3); CHECK(!m.live && !board.GRANTED && !board.gates); ++negative;
        board.enc[0].stale=true; span(150);
        CHECK(m.frame_error==3); ++negative;
        board.broken_high=pins::AU_SD; span(10);
        CHECK(m.rail==1); ++negative;
    }
};
int main(int argc,char** argv) {
    Verilated::commandArgs(argc,argv);
    Test test;
    test.exercise();
    auto& t=test;
    std::printf("{\"ticks\":%u,\"samples\":%u,\"diagnostic_words\":%u,"
       "\"scan_one_hot\":%u,\"negative_tests\":%u,\"driven_mask\":%u,"
       "\"minimum_gap_ticks\":%u,\"request\":%u,\"grant\":%u,\"first_gate\":%u}\n",
       t.t,t.samples,t.scan_words,t.scans,t.negative,t.mask,t.min_gap,t.request_at,t.prev_grant,t.first_gate);
    t.m.final();
}
