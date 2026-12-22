// Simulated counter and three Hall inputs. The C routine sees only EHInput.
// Neither the imposed counter failure nor the magnetic truth enter the law.
#pragma once
#include "../controller/hall.h"
#include <cmath>
#include <numbers>
#include <algorithm>

namespace contactless {
constexpr double circle=2.*std::numbers::pi;
struct Plant {
    double sign,bias,code[6],boundary[6],band[6],onset,failure,slip;
};
constexpr int length=18;
struct Test {
    Plant in;
    EHProfile tune;
    EHMemory history{};
    EHReading decoded{};
    double *trace=nullptr;
    unsigned capacity=0;
    unsigned word=0,prior_count=0;
    unsigned sector(double electrical,int motion) const {
        const auto &a=in;
        int k=5;
        while(k>=0 && electrical<a.boundary[k]+motion*a.band[k])k--;
        return unsigned(a.code[k<0?5:k]);
    }
    unsigned select(double electrical,int motion) const {
        double origin=in.boundary[0]+motion*in.band[0];
        double x=electrical-in.slip;
        return sector(x-circle*std::floor((x-origin)/circle),motion);
    }
    bool stuck(int tick) const {
        return tick>=in.onset && (in.failure==2 || in.failure==3);
    }
    unsigned receive(EAngleArrival& sample,unsigned id,double now,double hall,
                     double initial,int direction) {
        auto &a=in;
        int tick=int(id)-200;
        double diff=now-initial;
        auto raw=std::nearbyint((diff+.0008*std::sin(4.*diff+.41))*3200./circle+a.bias);
        unsigned count=unsigned((int(raw*a.sign)%3200+3200)%3200);
        unsigned fwd=select(hall,1),rev=select(hall,-1);
        if(!id)word=fwd;
        if(fwd==rev && (tick<a.onset || (a.failure!=1. && a.failure!=3.)))word=fwd;
        if(stuck(tick))count=prior_count;
        prior_count=count;
        EHInput x{1u,sample.serial,sample.capture,count,word};
        unsigned fail=eh_read(&tune,&history,&x,&decoded);
        sample.kind=6u;
        sample.bus_error=fail;
        sample.length=2;
        sample.data[0]=std::uint8_t(decoded.turn>>8);
        sample.data[1]=std::uint8_t(decoded.turn);
        if(tick>=0 && unsigned(tick)<capacity) {
            double *q=trace+length*tick;
            q[0]=now;q[1]=hall;q[2]=word;q[3]=double(count);
            q[4]=decoded.turn;q[5]=decoded.align;q[6]=history.changes;
            q[7]=fail;q[8]=direction;
        }
        return fail;
    }
    void keep(unsigned tick,double angle,const bench::Record& r,
              const short_test::Prepared& exec) {
        if(tick>=capacity)return;
        const auto &p=exec.state.h;
        double *t=trace+length*tick;
        t[9]=r.reported_position;t[10]=angle;t[11]=r.torque;t[12]=r.command;
        t[13]=r.peak;t[14]=r.q;t[15]=r.reported_speed;
        t[16]=p.observer.history[0];t[17]=r.read_q;
    }
};
inline thread_local Test* probe=nullptr;
}
