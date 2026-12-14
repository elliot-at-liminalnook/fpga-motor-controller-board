#pragma once
#include "Vmachine.h"
#include "carrier.hpp"
#include "bridge.hpp"
#include "motor.hpp"
#include <cstdio>
#include <array>
#include <algorithm>
#include <stdexcept>
#include <deque>
#include <string>
#include <cmath>
namespace bench {
constexpr int ticks_per_period=1800;
constexpr int ticks_us=36;
constexpr unsigned one_axis=63;
struct Input {
    double amps[2]{},load[2]{};
    unsigned mask=3, writes=0;
};
struct Faults {
    bool clock=false, power=false, stop=false, external=false;
    bool flip_current=false, reverse_encoder=false, swap_phases=false;
    bool invalid_position=false, stale=false, rail=false, swap_pins=false;
    bool stuck_rotor=false, stuck_joint=false, two_bit=false, delayed=false;
};
struct Hook {
    virtual ~Hook()=default;
    // For co-simulation: terminal voltage delivered during the previous step.
    virtual void exchange(drive::Motor*,const double*,double)=0;
};
struct TickMean {
    double q=0.,d=0.,squares=0.,dc=0.,torque=0.,alpha=0.,beta=0.,phase=0.;
    double lo=1.e100,hi=-1.e100;
    void add(const drive::Motor& x,double fraction) {
        q+=x.iq*fraction;
        d+=x.id*fraction;
        squares+=x.iq*x.iq*fraction;
        torque+=x.shaft_Nm*fraction;
        dc+=x.dc_A*fraction;
        alpha+=x.winding_v[0]*fraction;
        beta+=(x.winding_v[1]-x.winding_v[2])/drive::root3*fraction;
        lo=std::min(lo,x.iq);
        hi=std::max(hi,x.iq);
        phase=std::max(phase,drive::maxabs(x.i));
    }
};
struct Lab {
    TickMean mean[2];
    Vmachine m;
    Carrier pcb;
    Bridge bridge;
    drive::Motor motor[2];
    unsigned now=0;
    unsigned power_switch=0,cmd=0;
    unsigned branches=3,substeps=1,count_delay=0;
    double vbus=48., max_bus=48.;
    double offset_A[6]{},gain[6]{1,1,1,1,1,1},noise=0;
    double phase[6]{},sensors[6]{};
    unsigned rng=82938;
    uint64_t old_outputs=0;
    std::deque<uint64_t> delayed_bits;
    Faults fault{};
    Hook* cosim=nullptr;
    double last_written[2]{}, last_accepted[2]{};
    unsigned last_write[2]{},last_sample=0;
    unsigned first_pulse=0,over=0;
    double sampled_q[2]{},sampled_d[2]{};
    double last_sensor[6]{};
    Lab() {
        for(auto& a:motor) a.p.pole_C=pole_C;
    }
    double vary() {
        rng^=rng<<13; rng^=rng>>17; rng^=rng<<5;
        return (double(rng)*(2./4294967296.)-1.)*noise;
    }
    void prepare_observation() {
        for(unsigned a=0;a<2;a++) {
            int k=a*5;
            double u=word_amp(int16_t(observed(m,k)));
            double v=word_amp(int16_t(observed(m,k+1)));
            double w=word_amp(int16_t(observed(m,k+2)));
            double angle=observed(m,k+3)*2.*pi/65536.;
            double alpha=(2*u-v-w)/3.;
            double beta=(v-w)/drive::root3;
            last_accepted[a]=word_amp(int16_t(observed(m,k+4)));
            sampled_q[a]=-std::sin(angle)*alpha+std::cos(angle)*beta;
            sampled_d[a]=std::cos(angle)*alpha+std::sin(angle)*beta;
            last_sensor[3*a]=u; last_sensor[3*a+1]=v; last_sensor[3*a+2]=w;
        }
        last_sample=now;
    }
    void logic(const Input& in,bool reset) {
        if (!fault.clock) {
            m.pin_in=pcb.inputs();
            m.selected=in.mask;
            m.command_write=in.writes;
            m.command=pack(amp_word(in.amps[0]),amp_word(in.amps[1]));
            for(int a=0;a<2;a++) if(in.writes&(1<<a)) {
                last_written[a]=in.amps[a]; last_write[a]=now;
            }
            m.reset=reset;
            m.clk=0; m.eval(); m.clk=1; m.eval();
            if (m.sample) prepare_observation();
        }
        uint64_t sent=m.pin_out;
        if(fault.swap_pins) {
            for (auto pair:{std::make_pair(pins::AV_PWMH_SRC,pins::AW_PWMH_SRC),
                            std::make_pair(pins::AV_PWML_SRC,pins::AW_PWML_SRC)}) {
                if(bool(sent&pair.first)!=bool(sent&pair.second)) sent^=(pair.first|pair.second);
            }
        }
        pcb.step(sent);
        if (count_delay && ((m.pin_out&~old_outputs)&pins::SAMPLE_CLK)) {
            delayed_bits.push_back(pcb.wire_sd);
            if(delayed_bits.size()>count_delay) {
                if(fault.delayed) pcb.wire_sd=delayed_bits.front();
                delayed_bits.pop_front();
            }
        }
        old_outputs=m.pin_out;
        if (pcb.gates && !first_pulse) first_pulse=now;
        if(pcb.A_REL_CMD || pcb.B_REL_CMD) throw std::logic_error("support release in free bench");
        cmd=pcb.gates;
        if(((cmd&7)&(cmd>>3)) || (((cmd>>6)&7)&(cmd>>9)))
            throw std::logic_error("control overlap");
    }
    void drive(const Input& in) {
        bridge.step(cmd,pcb.A_ALLOW,pcb.B_DENY,pcb.WAKE,phase,ns_per_tick);
        auto& timeline=bridge.moves;
        power_switch=timeline.before;
        unsigned edge=0,grid=1;
        double cursor=0.;
        mean[0]=mean[1]=TickMean{};
        branches=3;
        while (grid<=substeps) {
            double boundary=ns_per_tick*grid/substeps;
            double until=edge<timeline.count ? std::min(timeline.edges[edge].at,boundary):boundary;
            double ns=until-cursor;
            if(ns>1.e-7) {
                double sub=ns*1.e-9;
                for(unsigned a=0;a<2;a++) {
                    unsigned word=(power_switch>>(6*a))&63;
                    if (fault.swap_phases && a==0)
                        word=(word&9) | ((word&18)<<1) | ((word&36)>>1);
                    motor[a].step(word,vbus,in.load[a],sub);
                    mean[a].add(motor[a],ns/ns_per_tick);
                }
                if (cosim) cosim->exchange(motor,in.load,sub);
                for(unsigned a=0;a<2;a++) {
                    const auto& x=motor[a];
                    for(int j=0;j<3;j++) {
                        int idx=(a==0 && fault.swap_phases && j>0)?3-j:j;
                        phase[3*a+j]=x.i[idx];
                    }
                }
                branches&=bridge.read(phase,sensors,ns,power_switch);
                cursor=until;
            }
            while(edge<timeline.count && timeline.edges[edge].at<=until+1.e-7) {
                auto& ev=timeline.edges[edge++];
                if (ev.active) power_switch|=ev.mask;
                else power_switch&=~ev.mask;
            }
            if(until>=boundary-1.e-7) ++grid;
        }
        if(power_switch!=bridge.conducting) throw std::logic_error("missed a switch transition");
        if(branches!=3 && !over) over=now;
        pcb.A_PH_OK=branches&1;
        pcb.B_PH_OK=branches&2;
        for(int i=0;i<6;i++) {
            double mv=sensors[i]*gain[i]-.5*offset_A[i];
            if (noise>0.) mv+=.5*vary();
            pcb.sensor_mv[i]=(fault.flip_current && i<3)?-mv:mv;
        }
        for(unsigned a=0;a<2;a++) {
            auto& e=pcb.enc[a];
            unsigned prev_ab=e.ab; bool prev_index=e.index;
            uint16_t prev_joint=e.joint;
            double direction=(a==0 && fault.reverse_encoder)?-1.:1.;
            e.position(direction*motor[a].theta(),motor[a].joint.q);
            if (!a && fault.stuck_rotor) { e.ab=prev_ab; e.index=prev_index; }
            if (!a && fault.stuck_joint) e.joint=prev_joint;
        }
        if(fault.two_bit) pcb.enc[0].ab^=3;
        pcb.enc[0].bad_crc=fault.invalid_position;
        pcb.enc[0].stale=fault.stale;
        pcb.broken_low=fault.rail?pins::AU_SD:0;
    }
    void step(const Input& in) {
        if (fault.stop) pcb.close=0;
        if (fault.power) pcb.PG12=false;
        if (fault.external) pcb.external=0;
        logic(in,false);
        drive(in);
        ++now;
    }
    void preamble(unsigned selected,double electrical_rad=0.) {
        for(auto& x:motor) x.p.check();
        if (!selected || selected>3 || !substeps || substeps>64 || vbus<1.)
            throw std::logic_error("invalid trial");
        Input quiet;
        for (int j=0;j<3;j++) { logic(quiet,true); ++now; }
        // During the stopped preamble a fixture can slowly position the rotor
        // from the index. Initial current and pole charge are zero. No PWM
        // pulses can occur before an active, freshly written command.
        for(unsigned j=0;j<20000*ticks_us && !pcb.GRANTED;j++) {
            if(electrical_rad!=0.) {
                double frac=std::clamp((double(j)/ticks_us-1000.)/4000.,0.,1.);
                for(int i=0;i<2;i++) {
                    auto& x=motor[i];
                    x.joint.q=electrical_rad*frac/(x.p.poles*x.p.gear);
                    pcb.enc[i].position(x.theta(),x.joint.q);
                }
            }
            pcb.close=j>=6000*ticks_us?3:0;
            pcb.key=j>=6500*ticks_us && j<9000*ticks_us?3:0;
            logic(quiet,false);
            if (pcb.gates || m.live) throw std::logic_error("unexpected startup motion");
            ++now;
        }
        if(!pcb.GRANTED || m.feedback_ok!=3 || m.live)
            throw std::logic_error("no startup grant");
        for(int k=0;k<8;k++) { logic(quiet,false); ++now; }
        // Reference epoch. One simultaneous command including a disabled
        // channel's explicit zero. No prior command survives the grant.
        if (!pcb.GRANTED || m.stage!=2) throw std::logic_error("grant unstable");
        now=0; last_sample=0;
    }
    ~Lab() {m.final();}
};
} // namespace bench
