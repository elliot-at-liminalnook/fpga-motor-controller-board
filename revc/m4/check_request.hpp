#pragma once
#include "../m0/request_cpu.hpp"

// The frame labelled k contains the computed request. Send its report
// on the k+1 marker and model a veto at k+2. The bank, timing and serial
// peripherals here are fixtures. Both endpoint calculations run as Thumb.
template<class Base>
struct Checked:Directed<Base> {
    using Parent=Directed<Base>;
    using Parent::source;
    using Parent::Parent;
    StageCPU reader_cpu{"request.text"};
    TagSetup setup{};
    PulsePacket packet{};
    unsigned result=0,tx=0,rx=0;
    int previous=0;
    unsigned short prior[8]{};

    void prepared(Circuit& c) override {
        Parent::prepared(c);
        auto& s=c.ctrl.cfg;
        require((s.n==6 || s.n==7) && s.half==1400 && this->lag==1,"report format");
        for(auto z:s.zero)require(z==0.f,"unsupported digital offset");
        s.session=setup.session=0x59b1;
        for(unsigned i=0;i<256;++i) {
            unsigned word=i<<8;
            for(unsigned k=0;k<16;++k) {
                word=((word<<1)^((word&0x8000u)?0x3d65u:0u))&65535u;
                if(k==7)setup.table[i]=s.polynomial[i]=static_cast<unsigned short>(word);
            }
            setup.upper[i]=static_cast<unsigned short>(word);
        }
    }
    static void retag(PulsePacket& p) {
        unsigned crc=0x59b1;
        for(unsigned k=0;k<14;++k) {
            crc^=((p.word[k/2]>>(8*(k%2)))&255u)<<8;
            for(int j=0;j<8;++j)crc=((crc<<1)^((crc&32768u)?0x3d65u:0u))&65535u;
        }
        p.word[7]=static_cast<unsigned short>(crc);
    }
    void sample(Circuit& c,unsigned at) override {
        Parent::sample(c,at);
        if(c.broken && source.fault=="cover") {
            c.ctrl.in.request_uA=-c.ctrl.in.request_uA;
            this->sent=c.ctrl.in.request_uA;
        }
    }
    void mark(int k) {
        if(k<source.when)return;
        auto& f=source.fault;
        if(f=="cover") {
            packet.word[6]=static_cast<unsigned short>(source.monitor->allowed);
            retag(packet);
        }
        if(f=="shift")packet.authorized=previous;
        if(k!=source.when)return;
        if(f=="flip_word")packet.word[6]^=8;
        if(f=="previous_word")std::copy_n(prior,8,packet.word);
        if(f=="short_wire")--packet.received;
        if(f=="slow_wire")packet.elapsed=991;
        if(f=="report_status")packet.status=1;
        if(f=="old_style") {packet.word[5]^=4096u;retag(packet);}
        if(f=="bad_interval")packet.previous=packet.now-4002;
        if(f=="outside") {packet.word[6]=0x8000;retag(packet);}
        if(f=="diff2") {packet.word[6]+=2;retag(packet);}
        if(f=="late_ok")packet.elapsed=990;
        if(f=="early_ok")packet.elapsed=930;
        if(f=="minor_alias") {
            packet.word[2]^=0x1004;
            packet.word[7]^=0x0864;
        }
        if(f=="alias") {
            for(unsigned j=0;j<8;++j)packet.word[j]^=aliases[j];
        }
    }
    bool report(Circuit& c,int k,double current,double peak) override {
        packet={};
        rx=result=0;
        tx=this->controller.count.busy+(this->controller.expected?3u:0u);
        if(c.active && !c.ctrl.next.stop) {
            packet.now=0xfff00000u+3875u*unsigned(k+1);
            packet.previous=packet.now-3875u;
            packet.older=packet.now-32u*3875u;
            packet.received=8;
            packet.elapsed=956;
            packet.sequence=unsigned(k+1);
            packet.authorized=source.monitor->allowed;
            std::copy_n(c.ctrl.next.wire,8,packet.word);
            mark(k);
            auto received=reader_cpu.run<PulsePacket,Anticipated>(packet,setup,request_stage);
            rx=reader_cpu.costs.busy()+reader_cpu.costs.words;
            result=received.bad;
            if(received.bad) {
                this->windows.at(k).good=false;
                this->copy[0]=this->copy[1]=0.;
            } else {
                this->copy[0]=received.report_u*this->sense.quantum;
                this->copy[1]=received.report_v*this->sense.quantum;
            }
            previous=source.monitor->allowed;
            std::copy_n(c.ctrl.next.wire,8,prior);
        }
        return Parent::report(c,k,current,peak);
    }
    void extra() override {
        Parent::extra();
        std::cout<<" "<<result<<" "<<tx<<" "<<rx<<" "<<this->acquisition.busy
                 <<" "<<this->midpoint<<" "<<this->last_conversion
                 <<" "<<packet.authorized<<" "<<packet.elapsed;
        for(auto w:packet.word)std::cout<<" "<<w;
    }
};
