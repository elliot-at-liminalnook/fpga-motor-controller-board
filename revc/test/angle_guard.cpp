#include "../m4/angle_guard.h"
#include <iostream>
#include <cstdlib>
#include <stdexcept>

static unsigned samples=0,relative=0,pitch=0,refused=0;

static AngleResult apply(const AnglePacket& p,AngleState& s,unsigned expected) {
    AngleResult r{};
    angle_check(&p,&s,&r);
    if(r.stop!=expected)throw std::logic_error("wrong veto cause");
    ++samples;
    refused+=r.stop!=0;
    return r;
}
static int residue(int x) {
    if(x< -32768)return x+65536;
    if(x>=32768)return x-65536;
    return x;
}
static AnglePacket packet(int value,unsigned frame,unsigned check,unsigned lower=0) {
    return {unsigned(value)&65535u,lower,0xfffffffeu+frame,0xffffa000u+frame*8400,
            (check&2u)?3u:1u,check};
}
int main() {
    // Every possible starting word straddles both sides of each limit.
    for(int k=0;k<65536;k++) {
        for(int dx: {-32768,-1537,-1536,-1,0,1,1536,1537,32767}) {
            AngleState s{};
            auto initial=packet(k,0,1);
            apply(initial,s,0);
            auto next=packet(k+dx,1,1);
            unsigned fault=std::abs(dx)>1536?4:0;
            auto r=apply(next,s,fault);
            if(r.movement!=residue(int(next.angle)-int(initial.angle)))
                throw std::logic_error("direction");
            ++relative;
        }
        for(int d: {-65,-64,-1,0,1,64,65}) {
            for(int dir: {-1,1}) {
                AngleState s{};
                int delta=137*dir;
                apply(packet(k,0,1),s,0);
                apply(packet(k+delta,1,1),s,0);
                unsigned fault=std::abs(d)>64?8:0;
                auto r=apply(packet(k+2*delta+d,2,1),s,fault);
                if(r.change!=d)throw std::logic_error("second difference");
                // Repeated signal and crossed timebase cannot clear a latched cause.
                apply(packet(k+3*delta+2*d,3,1),s,fault);
                if(fault) apply(packet(0,3,0),s,fault);
                ++relative;
            }
        }
    }
    for(int n=0;n<4096;n++) {
        for(int err: {-32768,-257,-256,-1,0,1,256,257,32767}) {
            AngleState s{};
            auto r=apply(packet((n*7%4096)*16+err,0,2,n),s,std::abs(err)>256?16:0);
            if(r.separation!=err)throw std::logic_error("wrong scale");
            ++pitch;
        }
    }
    for(unsigned n=0;n<11;n++) {
        AngleState s{};
        apply(packet(0,0,3),s,0);
        auto p=packet(0,1,3);
        switch(n) {
            case 0:p.good=0;break;
            case 1:p.good=1;break;
            case 2:p.good=2;break;
            case 3:p.angle=65536;break;
            case 4:p.reference=4096;break;
            case 5:p.checks=0;break;
            case 6:p.checks=1;p.good=1;break;
            case 7:p.sequence--;break;
            case 8:p.sequence++;break;
            case 9:p.clock--;break;
            default:p.clock+=8400;
        }
        unsigned reason=n<7?1:2;
        apply(p,s,reason);
        apply(packet(1234,55,3),s,reason);
    }
    std::cout<<"{\"checks\":"<<samples<<",\"relative\":"<<relative<<",\"reference\":"
             <<pitch<<",\"rejected\":"<<refused<<",\"data_errors\":11}\n";
}
