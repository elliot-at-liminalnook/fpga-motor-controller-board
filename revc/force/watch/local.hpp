#pragma once
// Host-only coupling between two emulated motor processors and a separately
// written policy evaluator. The test drives a brake model after a denial.
// No assumption of zero wire or computation time is required for replay.
#include "report.hpp"
namespace parallel_check {
#include "policy.c"
#undef ALWAYS
#undef PI2
#undef RAD_PER_COUNT
static std::ofstream history("review.log");

struct Verification {
    trial_wire::Channel a{0x1783},b{0x29d1};
    Mandate spec{};
    PolicyState state{};
    Predicted expected{};
    Reading snapshot{};
    int trip=-1,after=-1,when=0;
    unsigned why=0;
    std::string kind;
    void initialize(std::istream& in) {
        auto& p=spec;
        require(bool(in>>p.session>>p.key>>p.length>>p.duration>>p.cruise>>p.reaction
             >>p.progress>>p.contact_code>>p.distance>>p.retreat>>p.frequency>>p.upper_amp
             >>p.h0>>p.he0>>p.e0>>p.g0>>p.g1>>kind>>when>>after),
             "independent plan");
        require(valid_mandate(&p) && after>=-1 && after<=100 && when>=0,"plan range");
    }
    void judge(unsigned j,unsigned h,unsigned e,unsigned start_h,unsigned start_e,double force) {
        unsigned k=j/10;
        // The previous joint sample starts on the preceding 500 us boundary.
        unsigned start=k ? j-9u:0u;
        unsigned joint=(start_h==start && start_e==start)?k:~0u;
        unsigned cell=unsigned(std::lround(force*20.));
        // The lease is a model of two slots refreshed every millisecond.
        // It cannot outlive the motion plan. Simulate network loss below.
        unsigned expiry=std::min(spec.length,(k&~1u)+2u);
        snapshot={spec.session,spec.key,k,expiry,31u,joint,k+1u,h,e,cell};
        if(int(j)>=when) {
            if(kind=="expired")snapshot.expires=unsigned(when)/10;
            if(kind=="epoch")snapshot.session^=1;
            if(kind=="other")snapshot.key^=1;
            if(kind=="stale")snapshot.hand_id=k;
            if(kind=="stale_joint")snapshot.joint_id=k-1u;
            if(kind=="no_grant")snapshot.presence&=~4u;
            if(kind=="monitor_blind")snapshot.force=0;
            if(kind=="plus_one")snapshot.h=(h+1u)&65535u;
        }
        evaluate_policy(&spec,&snapshot,&state,&expected);
    }

    template<class Arm>
    void conclude(Arm& arm,const std::string& label,int j) {
        bool mutate=j==when;
        auto& h=arm.h.c;auto& e=arm.e.c;
        auto x=a.examine(h.ctrl,expected.shoulder,j,mutate && kind=="bad_crc",kind=="copy");
        auto z=b.examine(e.ctrl,expected.elbow,j);
        bool live=h.active && e.active;
        unsigned failure=x.error|(z.error<<8u)|(expected.stop<<16u);
        if(!live || h.ctrl.analog || e.ctrl.analog)failure|=1u<<27;
        if(expected.through<=unsigned(j))failure|=1u<<28;
        if(j>=when && kind=="starved")failure|=1u<<29;
        if(trip<0 && failure) {
            trip=j;why=failure;
            if(after>=0) {
                int stop=j+1+after;
                if(arm.arm.cut<0 || arm.arm.cut>stop) {
                    arm.arm.cut=stop;
                    arm.arm.cutoff=frame_s*stop;
                }
            }
        }
        history<<std::setprecision(12)<<label<<" "<<j<<" "<<snapshot.h<<" "<<snapshot.e
           <<" "<<snapshot.force<<" "<<snapshot.joint_id<<" "<<snapshot.hand_id
           <<" "<<expected.q<<" "<<expected.r<<" "<<expected.h<<" "<<expected.e
           <<" "<<expected.shoulder<<" "<<expected.elbow<<" "<<expected.retreat
           <<" "<<x.reported<<" "<<z.reported<<" "<<x.error<<" "<<z.error
           <<" "<<expected.stop<<" "<<expected.through<<" "<<live<<" "<<trip<<" "<<why<<"\n";
    }
    template<class Arm>
    void modify(Arm& arm,int j) {
        if(j!=when)return;
        // Change the actual request *before* the controller copies it
        // into the historical duplicate-command witness.
        if(kind=="reverse" || kind=="copy")arm.h.request=-arm.h.request;
        if(kind=="reverse_e")arm.e.request=-arm.e.request;
        if(kind=="low")arm.h.request+=.0002;
        if(kind=="push")arm.h.request+=.5;
        if(kind=="retreat") {
            arm.h.request=-22.522986;
            arm.e.request=-13.991722;
        }
    }
};
} // namespace parallel_check
