// Replace only the two phase-fault inputs in a disposable simulation.
// The held detector remains active as a separate observation.
#include "../plant/lab.hpp"
#include "../plant/hall.hpp"
#include <iostream>
#include <iomanip>
#include <string>
#include <vector>
#include <limits>
using namespace bench;

struct Detector {
    std::string name;
    hall::Config c{};
    hall::Contact leg[6]{};
    double needed=0.,largest=0.,pulse=0.,clock=0.;
    int culprit=-1;
    double event=-1.,withdraw=-1.;
    bool lost=false;
    void update(drive::Motor* m,double bus,double h,bool test) {
        hall::Response r(c.tau,c.post,h);
        clock+=h;
        for(int k=0;k<6;k++) {
            auto& p=leg[k];
            auto& a=m[k/3];
            double i=a.i[k%3];
            p.update(r,i,a.caps.v[k%3],bus,c.width);
            double peak=c.early(p.signature.y,p.edge.y);
            if(peak>needed) {needed=peak;if(!test) culprit=k;}
            largest=std::max(largest,std::abs(i));
            pulse=std::max(pulse,p.edge.y);
            if(test && !c.missing && event<0 &&
               p.sustained(c.late(p.signature.y,p.edge.y),
                           c.threshold*(1.+c.reference),h,c.prop)) {
                event=clock; withdraw=clock+c.disable; culprit=k;
            }
        }
        if(event>=0 && clock+1.e-8>=withdraw) lost=true;
    }
    void start() {
        event=withdraw=-1.; lost=false;
        needed=largest=pulse=clock=0.;
        culprit=-1;
        for(auto& p:leg) { p.duration=0.;p.above=false; }
    }
};

struct Observe:Hook {
    double bus=1.;
    bool fault=false;
    std::vector<Detector> options;
    void exchange(drive::Motor* motors,const double*,double h) override {
        for(auto& v:options) v.update(motors,bus,h*1.e9,fault);
    }
    void read(int n) {
        for(int i=0;i<n;i++) {
            Detector d;
            auto& c=d.c;
            if(!(std::cin>>d.name>>c.tau>>c.post>>c.spike>>c.width>>c.reference
                >>c.gain>>c.loss>>c.overdrive>>c.prop>>c.disable>>c.threshold>>c.missing))
                throw std::logic_error("detector");
            c.validate();
            options.push_back(d);
        }
    }
};

void wire(Lab& x,bool ok) {
    x.pcb.A_PH_OK=ok; x.pcb.B_PH_OK=ok;
}

// Legal but erroneous active voltage vectors on one output. A live
// heartbeat isolates this from clock loss. External gate permission must
// still be effective even if the output writer is stuck.
void upset(const Lab& x,Lab& y,const Detector& source,const std::string& name,
           int at,int step,int axis,unsigned high,int refine) {
    y.pcb=x.pcb; y.bridge=x.bridge; y.vbus=x.vbus;
    y.now=x.now; y.over=0; y.substeps=refine; y.power_switch=x.power_switch;
    for(int a=0;a<2;a++) y.motor[a]=x.motor[a];
    for(int k=0;k<6;k++) y.phase[k]=x.phase[k];
    Observe obs;
    obs.bus=x.vbus; obs.fault=true;
    obs.options.push_back(source);
    auto& d=obs.options[0];
    d.start();
    y.cosim=&obs;
    uint64_t raw=x.m.pin_out;
    for(auto bit:pins::pwm) raw&=~bit;
    unsigned gates=((7U^high)|(high<<3))<<(axis*6);
    int permission=-1,last=-1;
    double peak0=std::max(drive::maxabs(x.motor[0].i),drive::maxabs(x.motor[1].i));
    double peak=peak0,opposite=0.,trip_peak=0.;
    int when=0;
    Input quiet;
    const int end=180*ticks_us;
    for(int k=0;k<end;k++) {
        if(k==3)
            for(int b=0;b<12;b++) if(gates&(1U<<b)) raw|=pins::pwm[b];
        raw&=~(pins::MOD_A_LIVE|pins::MOD_B_LIVE);
        if((k%1800)<36) raw|=pins::MOD_A_LIVE|pins::MOD_B_LIVE;
        wire(y,!d.lost);
        y.pcb.step(raw);
        y.cmd=y.pcb.gates;
        if(!y.pcb.GRANTED && permission<0) permission=k;
        y.drive(quiet);
        if(d.largest>peak) {peak=d.largest;when=k+1;}
        if(d.event<0) trip_peak=peak;
        opposite=std::max(opposite,y.mean[1-axis].phase);
        if(y.power_switch || y.bridge.moves.count || y.bridge.moves.before) last=k+1;
        if(permission>=0 && k>permission+4*ticks_us) break;
        if(peak>=125.) break;
        ++y.now;
    }
    std::cout<<"F "<<name<<" "<<d.name<<" "<<at<<" "<<step<<" "<<axis<<" "<<high<<" "
        <<peak0<<" "<<peak<<" "<<when<<" "<<d.event<<" "<<permission<<" "<<last<<" "
        <<opposite<<" "<<trip_peak<<" "<<d.culprit<<" "<<(y.over?int(y.over-x.now):-1)<<"\n";
    y.cosim=nullptr;
}

void run(std::string name) {
    Lab x,y;
    int cycles,corner,delay;
    double angle,w,r,uH,cap_nf,ron,drop,tau,prop,noise,bias;
    int kp,ki;
    if(!(std::cin>>cycles>>angle>>w>>x.vbus>>x.substeps>>r>>uH>>cap_nf>>ron>>drop
         >>tau>>prop>>corner>>kp>>ki>>delay>>noise>>bias))
        throw std::logic_error("input");
    if(cycles<1 || corner<0 || corner>2 || delay!=0 || noise || bias || r<=0 || uH<=0 ||
       cap_nf<=0 || prop<0 || tau<0 || kp<1 || ki<1) throw std::logic_error("case");
    int count,spacing,span,refine;
    if(!(std::cin>>count>>spacing>>span>>refine) || count<1 || spacing<1 ||
        span<1 || span>cycles || refine<1 || refine>16) throw std::logic_error("sample");
    Observe obs;
    obs.bus=x.vbus;
    obs.read(count);
    x.cosim=&obs;
    x.m.trial_kp=kp; x.m.trial_ki=ki;
    x.pcb.shaped=true;
    for(auto& m:x.motor) {
        m.p.mode=drive::Spec::DYNO;
        m.p.wire_R=.001; m.p.L=uH*1.e-6; m.p.R=r;
        m.p.diode_V=drop; m.p.pole_C=cap_nf*1.e-9; m.p.switch_R=ron;
    }
    auto& o=x.bridge.opt;
    o.corner=corner; o.tau_ns=tau; o.driver_ns=prop;
    o.turn_on_scale=0.; o.turn_off_scale=0.;
    x.preamble(3,angle*pi/180.);
    Input in;
    int start=-1;
    for(int k=0;k<(cycles+2)*ticks_per_period;k++) {
        if(start<0 && x.m.epoch==ticks_per_period-1) start=k;
        int j=(k-start)%ticks_per_period,period=(k-start)/ticks_per_period;
        in.writes=0;
        if(start>=0 && j==0) {
            if(!(std::cin>>in.amps[0]>>in.amps[1])) throw std::logic_error("stimulus");
            in.writes=3;
        }
        if(start<0 && k==0) in.writes=3;
        double omega=w*std::clamp(((k-start)*tick_s-.0005)/.0015,0.,1.);
        x.motor[0].joint.w=omega; x.motor[1].joint.w=-omega;
        x.step(in);
        // Nuisance screen stays observational. Do not interrupt the
        // waveform when another detector would have rejected it.
        wire(x,true);
        if(start<0) continue;
        if(j!=x.m.epoch || x.m.live!=3 || !x.pcb.GRANTED || x.m.feedback_ok!=3)
            throw std::logic_error("invalid baseline");
        int n=period-(cycles-span);
        if(n>=0 && n%spacing==0 && (j==0 || j==434 || j==906 || j==1417)) {
            for(auto& d:obs.options)
                for(int a=0;a<2;a++) for(unsigned h=1;h<7;h++)
                    upset(x,y,d,name,n,j,a,h,refine);
        }
        if(j==ticks_per_period-1 && period==cycles-1) {
            for(auto& d:obs.options) {
                unsigned edges=0;
                for(auto& p:d.leg) edges+=p.edge.count;
                std::cout<<"H "<<name<<" "<<d.name<<" "<<d.needed<<" "<<d.largest<<" "
                    <<d.culprit<<" "<<d.pulse<<" "<<edges<<" "<<x.over<<"\n";
            }
            return;
        }
    }
    throw std::logic_error("no timing");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
}
