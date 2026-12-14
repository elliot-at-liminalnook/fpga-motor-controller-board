// Counter-rotating speed fixtures. Accept a separate stimulus every 50 us.
#include "../plant/lab.hpp"
#include <iomanip>
#include <iostream>
#include <string>
using namespace bench;
struct Window {
    double q=0.,d=0.,q2=0.,hi=-1.e10,lo=1.e10,maxi=0.,hard=0.;
    double e_on=0.,e_c=0.,e_reverse=0.,e_mass=0.;
    int events=0;
    void reset(const drive::Energy& e) {
        *this=Window{};
        e_on=e.bridge; e_c=e.charge; e_reverse=e.diode; e_mass=e.winding;
    }
    void observe(const Lab& x,int a) {
        const auto& w=x.mean[a];
        q+=w.q; d+=w.d; q2+=w.squares;
        hi=std::max(hi,w.hi); lo=std::min(lo,w.lo);
        maxi=std::max(maxi,w.phase);
        const auto& list=x.bridge.moves;
        for (unsigned k=0;k<list.count;k++) {
            auto& ev=list.edges[k];
            if(!ev.active) continue;
            unsigned bit=ev.mask>>(6*a)&63;
            if(!bit) continue;
            int phase=__builtin_ctz(bit)%3;
            // For positive winding current the upper device is the
            // hard turn-on. For negative current it is the lower one.
            double i=x.motor[a].i[phase];
            if(bit<8) i=-i;
            if(i>0.) hard+=i;
            events++;
        }
    }
    void emit(const Lab& x,int a) const {
        const auto& m=x.motor[a];
        const auto& e=m.e;
        const double n=ticks_per_period;
        auto power=[](double diff){return diff*20000.;};
        std::cout<<" "<<q/n<<" "<<d/n<<" "<<q2/n<<" "<<lo<<" "<<hi<<" "<<maxi
            <<" "<<x.sampled_q[a]<<" "<<x.last_accepted[a]
            <<" "<<word_amp(int16_t(a?x.m.actual_b:x.m.actual_a))
            <<" "<<power(e.bridge-e_on)<<" "<<power(e.charge-e_c)
            <<" "<<power(e.diode-e_reverse)<<" "<<power(e.winding-e_mass)
            <<" "<<hard<<" "<<events<<" "<<m.theta()*m.p.poles;
    }
};
void run(std::string name) {
    Lab x;
    int cycles,corner,delay;
    double angle,w,r,uH,cap_nf,ron,drop,tau,prop,noise,bias;
    int kp,ki;
    if(!(std::cin>>cycles>>angle>>w>>x.vbus>>x.substeps>>r>>uH>>cap_nf>>ron>>drop
         >>tau>>prop>>corner>>kp>>ki>>delay>>noise>>bias))
        throw std::logic_error("input");
    if(cycles<1 || corner<0 || corner>2 || delay<0 || r<=0 || uH<=0 || cap_nf<=0 ||
       prop<0 || tau<0 || kp<1 || ki<1) throw std::logic_error("case");
    x.m.trial_kp=kp; x.m.trial_ki=ki;
    x.noise=noise;
    x.offset_A[0]=x.offset_A[3]=bias;
    x.pcb.shaped=true;
    for(auto& m:x.motor) {
        m.p.mode=drive::Spec::DYNO;
        m.p.wire_R=.001; m.p.L=uH*1.e-6; m.p.R=r;
        m.p.diode_V=drop; m.p.pole_C=cap_nf*1.e-9; m.p.switch_R=ron;
    }
    auto& o=x.bridge.opt;
    o.corner=corner;
    o.tau_ns=tau; o.driver_ns=prop;
    o.turn_on_scale=0.; o.turn_off_scale=0.;
    x.preamble(3,angle*pi/180.);
    x.count_delay=delay*(ticks_us/2);
    x.fault.delayed=delay>0;
    Window z[2];
    Input in;
    int start=-1;
    for(int k=0;k<(cycles+2)*ticks_per_period;k++) {
        if(start<0 && x.m.epoch==ticks_per_period-1) start=k;
        int j=(k-start)%ticks_per_period,period=(k-start)/ticks_per_period;
        in.writes=0;
        if(start>=0 && j==0) {
            if(!(std::cin>>in.amps[0]>>in.amps[1])) throw std::logic_error("stimulus");
            in.writes=3;
            for(int a=0;a<2;a++) z[a].reset(x.motor[a].e);
        }
        if(start<0 && k==0) in.writes=3;
        double omega=w*std::clamp(((k-start)*tick_s-.0005)/.0015,0.,1.);
        x.motor[0].joint.w=omega; x.motor[1].joint.w=-omega;
        x.step(in);
        if(start<0) continue;
        if(j!=x.m.epoch) throw std::logic_error("epoch");
        for(int a=0;a<2;a++) z[a].observe(x,a);
        if(j!=ticks_per_period-1) continue;
        std::cout<<name<<" "<<period<<" "<<unsigned(x.m.live)<<" "<<unsigned(x.pcb.GRANTED)
                 <<" "<<x.over<<" "<<unsigned(x.m.feedback_ok);
        for(int a=0;a<2;a++) z[a].emit(x,a);
        std::cout<<"\n";
        if(period==cycles-1) return;
    }
    throw std::logic_error("no timing");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
}
