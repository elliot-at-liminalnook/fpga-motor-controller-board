#include "../plant/lab.hpp"
#include <iostream>
#include <string>
#include <iomanip>
using namespace bench;

struct Stimulus {
    std::string name;
    double amps,volts,speed,angle,uH,trip_ns;
    int corner,step,refine,extended;
};
struct Strategy {
    const char* name;
    int timeout; // numerical ticks from interruption to independent veto
    bool beating=false,no_current=false;
};
struct Stop {
    int withdrawn=-1,phase=-1;
    double end=-1.,peak=0.,when=0.,tail=0.,torque_impulse=0.,q=0.,minimum=1e6,maximum=-1e6;
    double peak_magnetic=0., initial_magnetic=0.;
    int culprit=-1;
};

Stop freeze(const Lab& x,Lab& y,const Strategy rule,int refine) {
    // Execute the wired logic and electronics from the captured state. All
    // six gate commands on each axis freeze at their actual contact levels.
    y.pcb=x.pcb;
    y.bridge=x.bridge;
    y.vbus=x.vbus;
    y.power_switch=x.power_switch;
    y.over=0;
    y.substeps=refine;
    y.now=x.now;
    for(int m=0;m<2;++m) y.motor[m]=x.motor[m];
    for(int j=0;j<6;++j) y.phase[j]=x.phase[j];
    Stop r;
    uint64_t raw=x.m.pin_out;
    Input quiet;
    r.initial_magnetic=x.motor[0].field();
    for(int k=0;k<180*ticks_us;++k) {
        if(rule.beating) {
            // A failed PWM writer with the rest of the clock still running.
            raw&=~(pins::MOD_A_LIVE|pins::MOD_B_LIVE);
            if((k%1800)<36) raw|=pins::MOD_A_LIVE|pins::MOD_B_LIVE;
        }
        if(rule.timeout>=0 && k>=rule.timeout) y.pcb.LOGIC_OK=false;
        if(rule.no_current) y.pcb.A_PH_OK=y.pcb.B_PH_OK=true;
        y.pcb.step(raw);
        if(!y.pcb.GRANTED && r.withdrawn<0) r.withdrawn=k;
        y.cmd=y.pcb.gates;
        y.drive(quiet);
        if(y.branches!=3 && r.phase<0) r.phase=k;
        if(y.power_switch || y.bridge.moves.before || y.bridge.moves.count) r.end=k+1;
        for(int n=0;n<6;n++) {
            if(std::abs(y.phase[n])>r.peak) {
                r.peak=std::abs(y.phase[n]);
                r.culprit=n;
                r.when=k+1;
            }
        }
        double q=y.mean[0].q;
        r.q+=q;
        r.minimum=std::min(r.minimum,q);
        r.maximum=std::max(r.maximum,q);
        r.torque_impulse+=y.motor[0].shaft_Nm*tick_s;
        r.tail=std::max(drive::maxabs(y.motor[0].i),drive::maxabs(y.motor[1].i));
        r.peak_magnetic=std::max(r.peak_magnetic,y.motor[0].field());
        if(r.withdrawn>=0 && k-r.withdrawn>4*ticks_us && r.tail<.01) break;
        if(r.peak>125.) break; // no extrapolation to a physical failure time
        ++y.now;
    }
    if(!std::isfinite(r.peak+r.q+r.initial_magnetic)) throw std::logic_error("stall data");
    return r;
}

void sweep(Stimulus p) {
    Lab x,y;
    x.vbus=p.volts;
    x.pcb.shaped=true;
    x.bridge.opt.corner=p.corner;
    x.bridge.opt.comparator_ns=p.trip_ns;
    for(auto& m:x.motor) {
        m.p.L=p.uH*1.e-6;
        m.p.wire_R=.001;
        m.p.mode=drive::Spec::DYNO;
    }
    x.preamble(3,p.angle*pi/180.);
    Input in;
    for(int k=0;k<ticks_us*4000;++k) {
        in.writes=k%(250*ticks_us)==0?3:0;
        in.amps[0]=in.amps[1]=k>=500*ticks_us?p.amps:0.;
        double w=p.speed*std::clamp((k*tick_s-.0005)/.0015,0.,1.);
        for(auto& m:x.motor) m.joint.w=w;
        x.step(in);
    }
    constexpr Strategy options[]={
        {"watch",-1},{"quick",36},{"moderate",180},{"slow",720},
        {"writer",-1,true},{"missing",-1,false,true},{"backup",36,false,true},
        {"writer_guard",2160,true}};
    unsigned old=x.pcb.gates;
    int edge=-1;
    for(int at=0;at<1800;++at) {
        in.writes=at==0?3:0;
        x.step(in);
        if(x.pcb.gates!=old) edge=at;
        old=x.pcb.gates;
        if(!x.pcb.GRANTED || x.m.live!=3) {
            std::cout<<"X "<<p.name<<" "<<at<<" "<<x.over<<" "<<unsigned(x.m.feedback_ok)<<"\n";
            return;
        }
        if(at%p.step && at!=edge && at!=edge+1 && at!=edge+36 && at!=1799) continue;
        unsigned gates=unsigned(x.pcb.gates);
        double before=std::max(drive::maxabs(x.motor[0].i),drive::maxabs(x.motor[1].i));
        for(int j=0;j<(p.extended?8:2);j++) {
            auto rule=options[j];
            auto r=freeze(x,y,rule,p.refine);
            std::cout<<"R "<<p.name<<" "<<at<<" "<<rule.name<<" "<<gates<<" "
                <<x.power_switch<<" "<<before<<" "<<x.mean[0].q<<" "<<r.peak<<" "
                <<r.culprit<<" "<<r.when<<" "<<r.phase<<" "<<r.withdrawn<<" "<<r.end
                <<" "<<r.tail<<" "<<r.minimum<<" "<<r.maximum<<" "<<r.torque_impulse<<" "<<r.initial_magnetic<<" "<<r.peak_magnetic<<"\n";
        }
    }
}

int main() {
    std::cout<<std::setprecision(12);
    Stimulus s;
    while(std::cin>>s.name) {
        if(!(std::cin>>s.amps>>s.volts>>s.speed>>s.angle>>s.uH>>s.trip_ns>>s.corner
                    >>s.step>>s.refine>>s.extended) || s.step<1 || s.refine<1) return 2;
        sweep(s);
    }
    return 0;
}
