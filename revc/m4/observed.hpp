// The receiving CPU inspects a captured copy of the actual simulated
// timer command. A bound on delivery and veto delay is checked separately.
#pragma once
#include "check_request.hpp"
#include "../m0/quick_edge.c"

template<class Base>
struct Observed:Checked<Base> {
    using Parent=Checked<Base>;
    using Parent::Parent;
    StageCPU pulse_cpu{"quick.text"};
    EdgeBank bank{};
    unsigned bad=0,cost=0,zero=0,previous[16][3]{};
    int period_fix=0;
    static constexpr int group=50;
    double time_base(int frame,const Circuit& c) const {
        // A dedicated marker anchors the 50 staggered observations.
        // Keep the midpoint near that of the primary acquisition.
        auto& p=c.pace;
        int offset=frame>int(this->frame)?p.actual:0;
        double start=frame*frame_s+(p.total+offset)*tick;
        return start+this->first+period_fix*1.e-6/p.rate+p.move(frame)*1.e-6;
    }
    double sample_at(int n,const Circuit& c) const {
        return time_base(n/group,c)+(n%group+.5)*this->period;
    }
    double position_at(int k,const Circuit& c) const {
        return time_base(k,c)+25.*this->period-this->filter;
    }
    void prepared(Circuit& c) override {
        Parent::prepared(c);
        require(c.prop>=0. && c.prop<50.e-9 && this->pairs==25,"preceding timer edge");
        period_fix=83;
        this->period=74.e-6/c.pace.rate;
        this->serial=0;
        this->windows.at(0)=typename Parent::Slice{};
        while(sample_at(this->serial,c)<0.) {
            ++this->windows[0].samples;
            ++this->serial;
        }
        this->due=sample_at(this->serial,c);
        this->angle_time=position_at(0,c);
        require(this->angle_time>0. && sample_at(49,c)<frame_s,"monitor window");
    }
    void motion(Circuit& c,double dt) override {
        auto n=this->serial,k=this->timing;
        Parent::motion(c,dt);
        if(this->serial!=n)this->due=sample_at(this->serial,c);
        if(this->timing!=k)this->angle_time=position_at(this->timing,c);
    }
    void begin(Circuit& c,int k) override {
        Parent::begin(c,k);
        bad=cost=zero=0;
        bank={};
        if(!c.active)return;
        auto& p=c.pace;
        p.trial=k;
        auto& a=c.ctrl.pending;
        bool inject=k==p.at_frame;
        if(inject) {
            if(p.issue==4)std::swap(a[0],a[1]);
            if(p.issue==5 || p.issue==6)
                std::copy_n(previous[(k-(p.issue==5?1:16))%16],3,a);
        }
        std::copy_n(a,3,previous[k%16]);
        if(!k)return; // balanced pre-arm fixture. No prior report.
        auto& expectation=this->target;
        require(expectation.sequence==unsigned(k),"command age");
        zero=expectation.epoch;
        bank.sequence=unsigned(k);
        auto events=c.schedule();
        for(auto e:events) {
            if(e.t>=frame_s/3.)break;
            if(e.type!=Circuit::OPEN && e.type!=Circuit::CLOSE)continue;
            for(unsigned ch=0;ch<3;ch++)if(e.word==(1u<<ch)) {
                bool up=e.type==Circuit::CLOSE;
                double error=(up?1.:-1.)*(ch==1 || k%2?-1.:1.)*p.edge_ns*.001;
                // The tap is on the timer output, upstream of the driver.
                double time=(k*8400+p.total)/168.+(e.t-c.prop)*1.e6+error;
                unsigned count=0xfff00000u+2u*ch+unsigned(std::floor(time*p.rate));
                (up?bank.rise:bank.fall)[ch]=static_cast<unsigned short>(count);
                bank.flags|=1u<<(ch+(up?0:3));
            }
        }
        require(bank.flags==63u,"unexpected physical edge count");
        if(inject) {
            if(p.issue==7)bank.flags^=2;
            if(p.issue==8) {bank.rise[2]+=30;bank.fall[2]+=30;}
            if(p.issue==9)bank.sequence--;
        }
        auto result=pulse_cpu.run<EdgeBank,CaptureDecision>(bank,expectation,edge_stage);
        cost=pulse_cpu.costs.busy()+pulse_cpu.costs.words;
        bad=result.bad;
    }
    bool report(Circuit& c,int k,double current,double peak) override {
        // Charge the complete current period even after a pulse veto.
        bool answer=Parent::report(c,k,current,peak);
        if(bad)c.ctrl.analog=true;
        return answer;
    }
    void extra() override {
        Parent::extra();
        std::cout<<" "<<bad<<" "<<cost<<" "<<bank.sequence<<" "<<bank.flags;
        for(auto a:bank.rise)std::cout<<" "<<unsigned((a-zero)&65535u);
        for(auto a:bank.fall)std::cout<<" "<<unsigned((a-zero)&65535u);
    }
};
