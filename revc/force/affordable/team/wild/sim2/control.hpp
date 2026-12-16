#pragma once
#include "measure.hpp"

namespace study {
struct Intent {
    double target=0.;
    bool opening=false;
    double correction=0.;
};
struct Servo {
    const Law& c;
    int update=0;
    double anchor=0.,x=0.,previous=0.,velocity=0.,mean=0.,corrected=0.,iq=0.;
    double ii=0.,id=0.,wanted=0.,iv=0.,want_v=0.,last_f=0.,demand=0.,error=0.;
    double previous_time=-1.,near=0.;
    bool valid=false;
    explicit Servo(const Law& law) : c(law) {
        require(whole(c.dc,0,1) && c.kt>0. && c.phase_L>0. && c.phase_R>0. &&
                c.ki>=0. && c.max_I>0. && c.mpr>0. && c.newton_A>0. && c.bus>0. &&
                whole(c.outer,1,100) && c.fc>0. && c.alpha>0. && c.alpha<=1. &&
                c.max_speed>0. && c.integ_limit>0. && c.voltage_limit>0. &&
                c.voltage_limit<=1. && c.slew>0. &&
                c.dither>=0. && c.dither<=c.max_I && c.dither_hz>=0. &&
                c.dither_hz<.5*fs && c.dither_end>c.dither_start &&
                c.near_rate>0. && c.near_speed>0. && c.near_newton<c.far_newton,
                "invalid estimates");
    }
    #include "motion.inc"
    double estimate(const Readings& r) {
        return c.load_scale*(r.raw-c.tare-c.temp_gain*r.temperature-
                        c.cross*r.side)-c.tip*r.accel;
    }
    // Baseline feedback in force with velocity damping. The only measured
    // position is the delayed shaft angle. Integral action loads the spring.
    void outer(const Readings& r,const Intent& u,int tick) {
        if(!tick) anchor=r.angle;
        x=(r.angle-anchor)*c.mpr;
        double elapsed=c.outer*dt;
        if(tick) {
            velocity+=c.alpha*((x-previous)/elapsed-velocity);
        }
        previous=x;
        if(r.time_force<0.) return;
        if(r.time_force>previous_time) {
            double span=valid ? r.time_force-previous_time : elapsed;
            previous_time=r.time_force;
            corrected=estimate(r);
            mean+=-std::expm1(-tau*c.fc*span)*(corrected-mean);
            valid=true;
        }
        if(!valid) return;
        if(c.mode>=3.) {shaped(u,elapsed);return;}
        double set=u.target,err=set-mean;
        double step=err*elapsed;
        double delta=clamp(c.kp*err,-c.kd*c.max_speed,c.kd*c.max_speed);
        double velocity_ref=0.;
        if(set>0. && set<=.06 && !u.opening) {
            velocity_ref=c.seek*clamp(err/max(.0098,set*.50),-1.,1.);
            delta*=.20;
        }
        double target=set+delta+c.kd*velocity_ref+iv;
        if(!u.opening && (c.mode<2. || mean>.004 || set>.060) && abs(target)<c.newton_A*c.max_I)
            iv=clamp(iv+c.ki*step,-c.integ_limit,c.integ_limit);
        if(u.opening) {
            iv=0.;
            velocity_ref=clamp(-x*80.,-c.leave,c.leave);
            target=c.kd*velocity_ref;
        }
        demand=target-c.kd*velocity;
        want_v=velocity_ref+delta/c.kd;
        double friction=0.;
        if(c.mode>=1.) {
            friction=(c.coulomb+c.traction*max(set,mean))*
                     std::tanh((demand-set)/max(.08,c.coulomb*.3));
            demand+=friction+c.drag*velocity;
        }
        double goal=clamp(demand/c.newton_A,-c.max_I,c.max_I);
        wanted=clamp(goal,wanted-c.slew*elapsed,wanted+c.slew*elapsed);
        error=err;
        last_f=set;
    }
    Power control(const Readings& r,const Intent& u,int tick,Log& z) {
        if(update==0) outer(r,u,tick);
        if(++update>=c.outer) update=0;
        const double electrical=r.angle*c.pairs+c.offset;
        const Vector axis=c.dc?Vector{1.,0.}:Vector::axis(electrical);
        const Vector direct=Vector{axis.b,-axis.a};
        iq=r.phase.dot(axis);
        double direct_i=r.phase.dot(direct);
        double vibration=0.;
        if(c.dither && !u.opening && valid) {
            double amp=c.dither*clamp((u.target-c.dither_start)/
                                     (c.dither_end-c.dither_start),0.,1.);
            vibration=amp*std::sin(tau*c.dither_hz*(tick*dt)+c.dither_rad);
        }
        double set=clamp(wanted+u.correction+vibration,-c.max_I,c.max_I);
        double err=set-iq;
        double limit=c.voltage_limit*(c.dc?1.:1./touch::root3);
        double bus=r.power>1.?r.power:c.bus;
        double speed=clamp(velocity,-c.max_speed*2.,c.max_speed*2.)/c.mpr;
        double bemf=c.kt*(c.dc?1.:2./3.)*speed;
        const double gain=min(.36/dt,c.current_band*tau);
        double p=c.phase_L*gain;
        double increment=min(.16,dt*gain)*c.phase_R;
        double q=c.phase_R*set+p*err+ii+bemf;
        double d=-p*direct_i+id;
        double amp=std::sqrt(q*q+d*d);
        if(amp>bus*limit) {
            const double factor=bus*limit/amp;
            q*=factor;d*=factor;
            z.saturate=1.;
        } else {
            ii=clamp(ii+increment*err,-.45*bus,.45*bus);
            id=clamp(id-increment*direct_i,-.45*bus,.45*bus);
        }
        z.request=u.target;z.q_adc=iq;z.amps=set;z.estimated=mean;
        z.sensed=r.raw;z.feedback=demand;z.encoder=x;z.velocity=velocity;
        z.desired_x=point;z.desired_v=want_v;z.raw_angle=r.angle;z.available=valid;
        z.estimate_age=valid ? tick*dt-previous_time : -1.;
        z.shear=r.side;
        return {(axis*q+direct*d)*(1./bus),!valid};
    }
};
struct Candidate {
    Motor motor;
    Instruments instruments;
    Servo servo;
    int tick=0;
    // wild: frictionless trim actuator state. Command uses only the
    // servo's filtered force estimate and the request.
    Noise trim_rng;
    double trim_i=0.,trim_cmd=0.,trim_force=0.,offload=0.;
    bool trim_on=false;
    double anchor_target=0.,since=0.;
    bool engaged=false;
    explicit Candidate(const Program& p)
       :motor(p),instruments(p),servo(p.law),trim_rng(p.w.seed,27181){
        wild_reaction=0.;
        const Law& c=p.law; const Rig& r=p.r;
        require(c.trim_max>=0. && c.trim_ki>=0. && c.trim_kp>=0. && r.trim_tau>0. &&
                r.trim_noise>=0. && c.trim_offload>=0. && c.trim_band>=0. &&
                c.trim_handover>0. && c.trim_handover<=1. && c.trim_settle>=0. &&
                c.trim_step>0. && c.trim_decay>0.,"invalid trim");
    }
    Log step(Frame u) {
        Log z{};
        const Law& c=servo.c;
        const Rig& r=motor.r;
        const bool opening=u.withdraw!=0.;
        if(c.trim) {
            // Low-pass the request; a request far from its recent history is a
            // new set point that the macro should reach before trim acts.
            anchor_target+=-std::expm1(-dt/max(.25*c.trim_settle,1.e-4))*(u.target-anchor_target);
            if(abs(u.target-anchor_target)>c.trim_step) since=0.;
            else since+=dt;
            const bool allowed=servo.valid && !opening && u.target>0. && servo.mean>c.trim_gate &&
                              since>=c.trim_settle && u.target>=c.trim_floor;
            if(!allowed) engaged=false;
            else if(!c.trim_engage || abs(u.target-servo.mean)<c.trim_engage ||
                    (c.trim_wait>0. && since>=c.trim_settle+c.trim_wait)) engaged=true;
            const bool active=allowed && engaged;
            trim_on=active;
            if(active) {
                double err=u.target-servo.mean;
                trim_i=clamp(trim_i+c.trim_ki*err*dt,-c.trim_max,c.trim_max);
                trim_cmd=clamp(c.trim_kp*err+trim_i,-c.trim_max,c.trim_max);
                // Optional slow hand-over of a persistent trim to the macro.
                offload+=c.trim_offload*dt*(trim_cmd-0.);
            } else {
                // Release gradually so a set-point change does not jolt the finger.
                trim_i=opening ? 0. : trim_i*std::exp(-dt/c.trim_decay); trim_cmd=trim_i; offload=0.;
            }
        }
        double macro_target=u.target+offload;
        if(c.trim && c.trim_band>0. && trim_on) {
            // Macro sees only error beyond the trim's band, plus any trim
            // beyond the hand-over level, so gear stiction is left alone
            // while the trim can still do the job.
            double h=c.trim_handover*c.trim_max;
            double e=u.target-servo.mean;
            double excess=trim_cmd-clamp(trim_cmd,-h,h);
            double e_macro=std::copysign(max(abs(e)-c.trim_band,0.),e)+excess;
            macro_target=servo.mean+e_macro;
        }
        servo.trim_hold=c.trim && trim_on;  // sim2: lets creep stand aside while the trim holds
        const Intent intent{macro_target,opening,u.current};
        const Power out=servo.control(instruments.latest,intent,tick,z);
        if(c.trim) {
            trim_force+=-std::expm1(-dt/r.trim_tau)*(r.trim_gain*trim_cmd-trim_force);
            u.external-=trim_force+r.trim_noise*trim_rng.unit();
            wild_reaction=r.trim_mount ? trim_force : 0.;
        }
        motor.advance(u,out,z);
        z.trim_N=trim_force;
        instruments.collect(tick,u,motor,z);
        ++tick;
        return z;
    }
};
} // namespace study
