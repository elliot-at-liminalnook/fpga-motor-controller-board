#pragma once
#include "witness.hpp"
#include "link.hpp"
#include "servo.hpp"

// Separate two-body loads. The FPGA sees the motor-side A/B/Z signals
// and independently serialized output position. No signal bypasses the
// existing receiver to correct the output torque or motor alignment.
namespace bench {
struct Job {
    std::string task, fault;
    int periods, event, lag, stride;
    double peak_accel, duration, gravity, bump, K, C, gap, drag, mass;
    double stop_ratio, wall_hz, wall_zeta, bandwidth, velocity_hz, accel_ff, gravity_ff;
    void read(std::istream& in) {
        if(!(in>>task>>fault>>periods>>event>>lag>>stride>>peak_accel>>duration
             >>gravity>>bump>>K>>C>>gap>>drag>>mass>>stop_ratio>>wall_hz>>wall_zeta
             >>bandwidth>>velocity_hz>>accel_ff>>gravity_ff) ||
            !(periods>100 && periods<=40000 && event>=0 && event<periods && lag>=0 && lag<=600
              && stride>0 && periods%stride==0 && duration>.001 && peak_accel>=0. && K>0.
              && C>=0. && gap>=0. && drag>=0. && mass>.1 && wall_hz>=0. && wall_zeta>=0.
              && stop_ratio>=0. && stop_ratio<=1. && (task=="move" || task=="wall" || task=="hold")))
            throw std::logic_error("joint exercise");
    }
    static constexpr double launch=.012,dwell=.025;
    double distance() const {return peak_accel*duration*duration*std::sqrt(3.)/10.;}
    double transfer(double t) const {
        return std::clamp((t-.004)/.008,0.,1.);
    }
    servo::Target target(double t,unsigned a) const {
        servo::Target ref;
        if(task!="hold") {
            double d=(a?-1.:1.)*distance();
            auto out=servo::move(t-launch,duration,d);
            auto back=servo::move(t-launch-duration-dwell,duration,d);
            ref={out.q-back.q,out.w-back.w,out.a-back.a,0.};
        }
        ref.load=(a?-1.:1.)*gravity*std::cos(ref.q)*transfer(t);
        return ref;
    }
};
struct Articulation : Hook {
    Job job;
    suspension::Device body[2];
    servo::Wall wall{};
    double eff=1., last_contact=0.,peak_contact=0.,hit=-1.,time=0.,absorbed=0.;
    double gear_loss[2]{},move_loss[2]{},motor_error[2]{};
    double delay_load=0.,released=0.;
    void prepare(Lab& lab,const Range& p,servo::Controller* controller) {
        eff=p.eff;
        for(int a=0;a<2;a++) {
            auto& m=body[a];
            // Retain the same rotor and vary the payload independently.
            m.Jr=.1*p.J;m.Jo=.9*p.J*job.mass;
            m.gravity=0.;m.link={job.K,job.C,job.gap,false};
            m.stationary(0.,0.,false);
            lab.motor[a].p.efficiency=1.;
            auto& g=controller[a].gains;
            g={p.J,p.kt*p.gear,eff,p.limit,job.bandwidth,.9,job.velocity_hz,job.accel_ff,job.gravity_ff};
            g.check();
        }
        if(job.task=="wall") {
            double w=servo::tau*job.wall_hz;
            wall={job.distance()*job.stop_ratio,p.J*w*w,2.*p.J*job.wall_zeta*w};
        }
        lab.cosim=this;
    }
    void exchange(drive::Motor* motors,const double* load,double dt) override {
        for(unsigned a=0;a<2;a++) {
            auto& m=body[a];auto& x=motors[a];
            const auto q0=m.output.q,r0=m.rotor.q;
            double contact=a ? 0. : wall.moment(q0,m.output.w);
            double link=m.link.coupling(m.rotor,m.output);
            double dry=servo::mesh_loss(x.output_Nm,link,eff);
            double toward=load[a]*std::cos(q0)+(a?0.:delay_load)+contact;
            m.advance(dt,x.output_Nm,-toward,dry,job.drag);
            gear_loss[a]+=dry*std::abs(m.rotor.q-r0);
            move_loss[a]+=job.drag*std::abs(m.output.q-q0);
            motor_error[a]+=x.output_Nm*((m.rotor.q-r0)-x.joint.w*dt);
            if(!a) {
                last_contact=contact;
                if(contact>0. && hit<0.) hit=time;
                peak_contact=std::max(peak_contact,contact);
                absorbed+=contact*(m.output.q-q0);
            }
            x.joint.q=m.rotor.q;x.joint.w=m.rotor.w;
        }
        time+=dt;
    }
    // Replace the rigid output sample after the electro-mechanical step.
    // The next step's clock may latch this exact value into its packet.
    std::deque<uint16_t> delay;
    uint16_t held=0;
    void encode(Lab& x,bool event) {
        uint16_t current=angle_word(body[0].output.q);
        if(job.lag) {
            delay.push_back(current);
            current=0;
            if(delay.size()>size_t(job.lag*ticks_us)) {
                current=delay.front();delay.pop_front();
            }
        }
        if(event && job.fault=="offset") current+=64;
        if(!event || job.fault!="frozen") held=current;
        x.pcb.enc[0].joint=held;
        x.pcb.enc[1].joint=angle_word(body[1].output.q);
    }
};
} // namespace bench
