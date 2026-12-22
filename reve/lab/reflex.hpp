#pragma once
// Private fixture. The physical plant feeds the sensor, never the controller.
#include "effect.h"
#include "reflex.h"
#include <array>
#include <cmath>
#include <fstream>
#include <vector>

namespace evidence {
struct Delay {
    int frame{},sample{};
    double bridge{},accel{};
};

struct Instruments {
    double point{},skew{},ag{},ab{},tg{},tb{},wobble{},frequency{},phase{};
    double gravity{},dt{},lsb{},step{},upper{},reach{},limit{};
    double lag[2][2][56]{};
    bool single{};
    std::vector<Delay> times;
    std::array<double,64> torque{},sensed{};
    std::ofstream log{"packets.log"};
    double angle{},vx{},vy{};
    int completed=0,next=0;
    void configure(std::istream& input) {
        int n=0;
        input>>n>>gravity>>dt>>lsb>>step>>upper>>reach>>limit;
        require(n>0 && n<=3200 && dt==50.e-6 && step>0. && lsb>0.,"instruments");
        input>>point>>skew>>ag>>ab>>tg>>tb>>wobble>>frequency>>phase>>single;
        for(auto &channel:lag)for(auto &parity:channel)
            for(auto &weight:parity)input>>weight;
        times.resize(n);
        for(auto &sample:times)input>>sample.frame>>sample.sample>>sample.bridge>>sample.accel;
        require(bool(input),"truncated instrumentation");
    }
    template<class Plant>
    void measure(const Plant& arm,int j) {
        require(j==completed,"missing integration interval");
        double h=arm.q.h, now=h+arm.q.e, dh=arm.w.h, speed=dh+arm.w.e;
        double x=-upper*dh*std::sin(h)-point*speed*std::sin(now);
        double y= upper*dh*std::cos(h)+point*speed*std::cos(now);
        double rotation=(angle+now)*.5+skew;
        double acc=-(x-vx)/dt*std::sin(rotation)+((y-vy)/dt+gravity)*std::cos(rotation);
        acc+=wobble*gravity*std::sin(6.283185307179586*frequency*(j+.5)*dt+phase);
        vx=x;vy=y;angle=now;
        torque[j%64]=(arm.main_impulse+(single?0.:arm.backup_impulse))/dt;
        sensed[j%64]=acc;
        ++completed;
    }
    bool poll(int j,Word& item) {
        require(completed==j,"actor read ahead");
        if(next>=(int)times.size())return false;
        const auto& read=times[next];
        require(read.frame>=j,"dropped instrumentation");
        if(j<read.frame)return false;
        double mt=0.,a=0.;
        for(int i=0;i<56;++i) {
            int index=std::max(read.sample-i-1,0);
            require(index<completed && index>=completed-64,"acquisition outside past");
            mt+=lag[0][next%2][i]*torque[index%64];
            a+=lag[1][next%2][i]*sensed[index%64];
        }
        mt=tg*mt+tb+read.bridge;
        a=ag*a+ab+read.accel;
        item.frame=j;item.id=next++;
        item.valid=std::abs(mt)<limit && std::abs(a)<gravity*16.;
        item.torque=int(std::nearbyint(std::clamp(mt,-limit,limit)/lsb));
        item.accel=int(std::clamp(std::nearbyint(a/step),-32768.,32767.));
        log<<j<<" "<<item.id<<" "<<item.torque<<" "<<item.accel<<" "<<item.valid<<"\n";
        return true;
    }
};

// This observer sees exactly the handshake and proposed request words. It
// checks the original decision, including during provisional control, then
// predicts the bounded command separately for the existing report decoder.
struct Authority {
    Scale scale{};
    Agreement event{};
    unsigned mode=0;
    ERState manager{};
    ERAction output{};
    int previous[2]{},plan[2]{},anchor[2]{},allowed[2]{},age=0;
    std::ofstream history{"decision.log"};
    void initialize(std::istream& in) {
        in>>mode;
        require(mode<=4,"response mode");
        for(int& x:scale.tap)in>>x;
        in>>scale.bias;
        effect_start(&event,&scale);
    }
    template<class Rig>
    void deny(Rig& r,int j,unsigned why) {
        auto& observer=r.review;
        if(observer.trip<0) {
            observer.trip=j;
            observer.why=why;
            int off=j+1+observer.after;
            if(r.arm.cut<0 || r.arm.cut>off) {
                r.arm.cut=off;
                r.arm.cutoff=frame_s*off;
            }
        }
    }
    template<class Rig>
    void issue(Rig& r,int j,const Word* packet) {
        auto &watch=r.review;
        auto &target=watch.expected;
        if(j%10==0) {
            plan[0]=int(std::lround(r.h.request*1.e6));
            plan[1]=int(std::lround(r.e.request*1.e6));
        }
        const int raw[2]={target.shoulder,target.elbow};
        int claim=!(j%10) && event.report<0 && r.touch.seen>=2.;
        if(watch.trip<0) {
            int err=effect_update(&event,&scale,j,packet,claim,10);
            bool pending=(event.effect>=0)!=(event.report>=0);
            int mismatch=std::abs(raw[0]-std::lround(plan[0]*.00016384))>1 ||
                         std::abs(raw[1]-std::lround(plan[1]*.00032768))>1;
            if(pending && age==0)std::copy_n(previous,2,anchor);
            age=pending?age+1:0;
            unsigned valid=!mismatch && !target.stop && target.through>unsigned(j);
            if(err)deny(r,j,(1u<<30)+unsigned(err));
            unsigned refusal=er_step(&manager,unsigned(j),mode,plan[0],plan[1],
                                      unsigned(pending),valid,unsigned(err!=0),&output);
            if(refusal)deny(r,j,(1u<<29)+refusal);
            for(int k=0;k<2;k++) {
                if(pending && mode) {
                    double scale_factor=mode==1?1.:mode==2?0.:mode==3?.5:1.-.1*age;
                    allowed[k]=int(std::lround(double(anchor[k])*scale_factor));
                } else allowed[k]=raw[k];
                previous[k]=allowed[k];
            }
        } else output={};
        // While the request is vetoed at the decision layer the two legacy
        // circuits still run until the independently modeled gate cut.
        target.shoulder=allowed[0];target.elbow=allowed[1];
        r.h.request=output.issue[0]*1.e-6;
        r.e.request=output.issue[1]*1.e-6;
        history<<j<<" "<<plan[0]<<" "<<plan[1]<<" "<<raw[0]<<" "<<raw[1]<<" "
               <<event.report<<" "<<event.effect<<" "<<event.cause<<" "<<output.provisional
               <<" "<<output.issue[0]<<" "<<output.issue[1]<<" "<<output.veto<<"\n";
    }
    template<class Watch>
    void restore(Watch& watch,int h,int e) {
        watch.expected.shoulder=h;
        watch.expected.elbow=e;
    }
};
} // namespace evidence
