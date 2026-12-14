#pragma once
#include "lab.hpp"
#include <map>
#include <fstream>
#include <sstream>
#include <string>
#include <iomanip>
#include <utility>
#include <limits>

namespace bench {
struct Config {
    std::map<std::string,std::string> fields;
    explicit Config(const std::string& path) {
        std::ifstream f(path);
        if (!f) throw std::invalid_argument("missing configuration");
        std::string key,v;
        while(f>>key>>v) if (!fields.emplace(key,v).second)
            throw std::invalid_argument("duplicate key "+key);
        if (!f.eof()) throw std::invalid_argument("configuration syntax");
    }
    std::string text(const std::string& k) {
        std::string val=fields.at(k);
        fields.erase(k);
        return val;
    }
    double number(const std::string& k) {
        auto s=text(k);
        size_t n=0; double v=std::stod(s,&n);
        if(!std::isfinite(v) || n!=s.size()) throw std::invalid_argument("bad "+k);
        return v;
    }
    int integer(const std::string& k) {
        auto v=number(k);
        if (v!=std::round(v) || std::abs(v)>1e9)
            throw std::invalid_argument("not an integer "+k);
        return int(v);
    }
};
struct Span {
    double q=0,d=0,qq=0,hi=-1.e100,lo=1.e100,peak=0,torque=0,dc=0;
    double winding_a=0,winding_b=0,prev_loss=0;
    int n=0;
    void see(const TickMean& x) {
        ++n;
        q+=x.q; d+=x.d; qq+=x.squares;
        hi=std::max(hi,x.hi); lo=std::min(lo,x.lo);
        peak=std::max(peak,x.phase);
        torque+=x.torque;
        dc+=x.dc;
        winding_a+=x.alpha;
        winding_b+=x.beta;
    }
    void write(std::ostream& o,const Lab& x,int a,const Input& in) const {
        auto& y=x.motor[a];
        double estimated=word_amp(int16_t(observed(x.m,10+a)));
        o<<','<<in.amps[a]<<','<<in.load[a]<<','<<x.last_accepted[a]<<','<<estimated
         <<','<<x.sampled_q[a]<<','<<q/n<<','<<d/n<<','<<std::sqrt(qq/n)
         <<','<<lo<<','<<hi<<','<<peak<<','<<torque/n<<','<<y.joint.q<<','<<y.joint.w
         <<','<<dc/n<<','<<winding_a/n<<','<<winding_b/n<<','<<y.e.dc<<','<<y.e.winding
         <<','<<y.e.bridge<<','<<y.e.diode<<','<<y.e.charge<<','<<y.e.shunt<<','<<y.e.wire
         <<','<<y.e.gear<<','<<y.e.external<<','<<y.field()<<','<<y.kinetic()<<','<<y.e.floating
         <<','<<y.balance()<<','<<y.kcl;
    }
    static void header(std::ostream& o,std::string a) {
        for(auto k:{"command_A","load_Nm","staged_A","rtl_q_A","observed_q_A",
                    "mean_q_A","mean_d_A","rms_q_A","min_q_A","max_q_A","phase_peak_A",
                    "shaft_Nm","position_rad","speed_rad_s","dc_A","winding_alpha_V",
                    "winding_beta_V","supply_J","winding_J","switch_J","diode_J",
                    "pole_J","shunt_J","wire_J","gear_J","load_J","stored_J","kinetic_J",
                    "residual_float_J","balance_J","kcl_A"}) o<<','<<a<<'_'<<k;
    }
};

// A stimulus generator separated from the bit-accurate control and plant.
// Time zero is the first fresh command after the independent permission test.
struct Schedule {
    int periods,command_period,start,alter,duration,lag,mask,reference;
    double target[2],load[2],angle,link_change;
    std::string event;
    bool changed=false;
    explicit Schedule(Config& input,Lab& x) {
        auto number=[&](const char* k) {return input.number(k);};
        auto integer=[&](const char* k) {return input.integer(k);};
        periods=integer("periods"); command_period=integer("packet_us")*ticks_us;
        start=integer("start_us")*ticks_us; alter=integer("alter_us")*ticks_us;
        duration=integer("duration_us")*ticks_us;
        mask=integer("mask"); reference=integer("trace_us")*ticks_us;
        lag=integer("lag_us"); x.count_delay=lag*18;
        event=input.text("event");
        target[0]=number("A"); target[1]=number("B");
        load[0]=number("load_A"); load[1]=number("load_B");
        angle=number("angle_deg")*pi/180.;
        x.substeps=integer("refine");
        x.vbus=number("volts"); link_change=number("disturbance_V");
        x.pcb.shaped=integer("shaped");
        x.bridge.opt.pin_only=integer("bypass_bridge");
        x.bridge.opt.tau_ns=number("rc_ns");
        x.bridge.opt.turn_on_scale=number("ton");
        x.bridge.opt.turn_off_scale=number("toff");
        x.bridge.opt.driver_ns=number("driver_ns");
        x.bridge.opt.comparator_ns=number("trip_ns");
        x.bridge.opt.corner=integer("trip_corner");
        x.bridge.opt.sense=Options::Sense(integer("shunt"));
        x.noise=number("noise_A");
        double offset=number("offset_A");
        for(int i=0;i<6;i++) x.offset_A[i]=offset*(i%3==1 ? 1. : i%3==2?-1.:0.);
        drive::Spec p;
        p.pole_C=number("pole_nF")*1e-9;
        p.mode=integer("locked")?drive::Spec::CLAMP:drive::Spec::FREE;
        p.R=number("R"); p.L=number("L"); p.Kt=number("kt");
        p.efficiency=number("eff"); p.inertia=number("inertia"); p.gear=number("gear");
        p.switch_R=number("switch_R");p.wire_R=number("wire_R");
        p.diode_V=number("diode_V");p.viscous=number("viscous");
        x.motor[0].p=x.motor[1].p=p;
        if(!input.fields.empty()) throw std::invalid_argument("unconsumed parameter");
        if(p.gear!=8 || x.bridge.opt.corner<0 || x.bridge.opt.corner>2 ||
           x.bridge.opt.sense>Options::HOT || periods<1 || periods>50000 ||
           lag<0 || lag>500 || start<0 || alter<0 || duration<0 ||
           command_period<=1 || mask<1 || mask>3 || x.substeps<1 || x.substeps>32)
            throw std::invalid_argument("trial range");
    }
    void apply(Lab& x,Input& i) {
        int t=int(x.now);
        i.mask=mask;
        i.writes=(t%command_period)==0?3:0;
        for(int a=0;a<2;a++) {
            i.amps[a]=(mask&(1<<a)) && t>=start?target[a]:0.;
            i.load[a]=t>=alter?load[a]:0.;
        }
        if(t<alter) return;
        changed=true;
        bool live=duration==0 || t<alter+duration;
        auto& f=x.fault;
        if (event=="step") return;
        if (event=="reverse") { i.amps[0]*=-1.; i.amps[1]*=-1.; }
        else if (event=="zero") { i.amps[0]=0.; i.amps[1]=0.; }
        else if (event=="lost_a") { if(live) i.writes&=2; }
        else if (event=="lost_all") { if(live) i.writes=0; }
        else if (event=="clock") f.clock=live;
        else if (event=="stop") { f.stop=live; if(!live) x.pcb.close=3; }
        else if (event=="external") { f.external=live; if (!live) x.pcb.external=3; }
        else if (event=="supply") { f.power=live; if (!live) x.pcb.PG12=true; }
        else if (event=="volts") x.vbus=link_change;
        else if (event=="sign") f.flip_current=live;
        else if (event=="encoder") f.reverse_encoder=live;
        else if (event=="swap") f.swap_phases=live;
        else if (event=="pin") f.swap_pins=live;
        else if (event=="delay") f.delayed=live;
        else if (event=="crc") f.invalid_position=live;
        else if (event=="stale") f.stale=live;
        else if (event=="stream") f.rail=live;
        else if (event=="stuck") f.stuck_rotor=f.stuck_joint=live;
        else if (event=="stuck_rotor") f.stuck_rotor=live;
        else if (event=="stuck_joint") f.stuck_joint=live;
        else if (event=="jump") f.two_bit=live;
        else throw std::invalid_argument("unknown event "+event);
    }
};
} // namespace bench
