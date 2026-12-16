#pragma once
// Reuse the report encoder and decoder, with the original one-code rule.
// The existing arm fixture supplies the *used* six raw groups, timer values
// and accepted request. Model the serial transfer as an atomic copy.
namespace trial_wire {
#include "request_stage.c"
struct Settings {
    unsigned n,session;
    float units;
    unsigned short polynomial[256];
};
struct Result {
    unsigned pulse[3];
    unsigned short wire[8];
};
#include "share_request.h"

struct Verdict {int reported=0,delta=0; unsigned error=0;};

struct Channel {
    TagSetup rx{};
    Settings tx{};
    explicit Channel(unsigned seed) {
        tx.session=rx.session=seed;
        for(unsigned k=0;k<256u;k++) {
            unsigned rem=k*256u;
            for(unsigned j=0;j<16u;j++) {
                rem=((rem<<1u)&65535u)^((rem&32768u)?0x3d65u:0u);
                if(j==7u)rx.table[k]=tx.polynomial[k]=static_cast<unsigned short>(rem);
            }
            rx.upper[k]=static_cast<unsigned short>(rem);
        }
    }
    template<class Ctrl>
    Verdict examine(const Ctrl& k,int allowed,unsigned j,bool corrupt=false,bool copy=false) {
        auto& in=k.in;
        auto& bank=k.next;
        require(k.cfg.n==6 && k.cfg.half==1400,"report profile");
        tx.n=k.cfg.n;
        tx.units=k.cfg.units;
        if(bank.stop)return {0,0,128};
        Result item{};
        int sums[2]={};
        for(unsigned i=0;i<2;++i)
            for(unsigned n=0;n<tx.n;++n)sums[i]+=int(in.raw[n][i])-2048;
        float amps=std::clamp(float(in.request_uA)*.000001f,-k.cfg.cap_A,k.cfg.cap_A);
        for(unsigned i=0;i<3u;++i) {
            item.pulse[i]=bank.sequence.width[0][i];
            require(item.pulse[i]==bank.pulse[i],"published pulse");
        }
        report_request(&tx,&item,in.sequence,sums[0],sums[1],amps);
        PulsePacket p{};
        p.sequence=j+1u;
        p.authorized=allowed;
        p.elapsed=956;
        p.received=8;
        p.now=(32+j)*3875u;p.previous=p.now-3875u;p.older=p.now-32u*3875u;
        std::copy_n(item.wire,8,p.word);
        if(corrupt)p.word[6]^=0x8000;
        int recorded=(int(p.word[6])^32768)-32768;
        if(copy)p.authorized=recorded; // deliberate failure control
        Anticipated observed{};
        request_stage(&p,&observed,&rx);
        return {recorded,recorded-allowed,observed.bad};
    }
};
} // namespace trial_wire
