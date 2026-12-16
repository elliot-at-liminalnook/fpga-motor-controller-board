#pragma once
// Embedded study: (1) the mode 3/4 servo of control.hpp + motion.inc rewritten
// on the counting/rounding scalar N, (2) an independent supervisor (Guard)
// that owns permission, cutoff, residual bounds, sensor plausibility and
// fallback, (3) injected faults from rig.def fault_at/fault/fault_size.
// The plant, instruments and frozen Servo are unchanged copies.
#include "control.hpp"
#include "num.hpp"
#include <memory>

namespace study { namespace emb {

#define FIELD(k,default_value) N k;
struct LawN {
#include "law.def"
};
#undef FIELD
inline LawN convert(const Law& a) {
    LawN b;
#define FIELD(k,default_value) b.k=N(a.k);
#include "law.def"
#undef FIELD
    return b;
}

// Literal transcription of study::Servo (modes 3 and 4 only) on N.
struct EServo {
    const Law& raw_law;
    LawN c;
    int update=0,pending=-1;
    double h;            // inner period, s
    std::uint64_t lcg;
    N anchor=0.,x=0.,previous=0.,velocity=0.,mean=0.,corrected=0.,iq=0.;
    N ii=0.,id=0.,wanted=0.,iv=0.,want_v=0.,last_f=0.,demand=0.,error=0.;
    N previous_time=-1.,near=0.;
    double anchor_raw=0.;
    bool valid=false,anchored=false;
    N point=0.,last_request=0.,move=0.,feed=0.;
    explicit EServo(const Law& law):raw_law(law),c(convert(law)),
        h(dt*law.inner_div),lcg(std::uint64_t(law.jitter_seed)*6364136223846793005ull+1442695040888963407ull) {
        Servo check(law); // reuse the frozen validation
        require(law.mode>=3. && whole(law.force_div,1,64) && whole(law.inner_div,1,8) && whole(law.jitter_ticks,0,64) &&
                law.jitter_ticks<law.outer && law.skip_prob>=0. && law.skip_prob<1.,"embedded servo supports modes 3-4");
    }
    int draw(int n) {
        lcg=lcg*6364136223846793005ull+1442695040888963407ull;
        return int((lcg>>33)%std::uint64_t(n+1));
    }
    N length(N f,N object) const {
        f=max(f,0.);
        N tendon=2*f/(c.spring+sqrt(c.spring*c.spring+2*c.spring_curve*f));
        N shell=cbrt(1.e-12+f/9e8);
        for(int i=0;i<3;++i)
            shell-=(shell*(23.7+9e8*sq(shell))-f)/(23.7+2.7e9*sq(shell));
        N in=min(shell,.00026);
        if(shell>in) {
            N rest=max(0.,f-in*(23.7+9.e8*sq(in)));
            N a=23.7+2.7e9*sq(in);
            N b=24000./.00035+5.4e9*in;
            N knee=.00035;
            N threshold=knee*(a+.5*b*knee);
            in+=rest>threshold ? knee+(rest-threshold)/(a+b*knee) :
                          2*rest/(a+sqrt(a*a+2*b*rest));
        }
        return tendon+in+object*sqrt(f);
    }
    // Split-rate option (force_div>1): the force-shaping part (comp, length(),
    // correction, feed) runs every force_div outer updates; the reference
    // integration and stiff position/velocity feedback run every outer update.
    int slow=0;
    N req_hold=0.;
    void shaped(const Intent& u,N elapsed) {
        N set=u.target;
        N force=max(0.,mean);
        N error_f=set-mean;
        N mix=c.mode>=4. ? clamp((max(set,force)-c.near_newton)/
                         (c.far_newton-c.near_newton),0.,1.) : N(1.);
        if(slow==0) {
        const N fast=elapsed;
        elapsed=elapsed*c.force_div;
        N fmid=max(.001,.5*(set+force));
        N comp=1./sqrt(sq(c.spring)+2.*c.spring_curve*fmid)
                           +.50*c.model_d/sqrt(fmid);
        comp+=.014/(1.+sq(fmid/.012))+.000055;
        comp=clamp(comp,.00025,.025);
        const bool active=abs(set-last_request)>1.e-10;
        N desired=0.;
        if(active && last_request>0. && set>0.)
            desired=c.spring_v*(length(set,c.model_d)-length(last_request,c.model_d))/elapsed;
        desired=clamp(desired,-c.max_speed,c.max_speed);
        feed+=-expm1(-tau*c.rate_hz*elapsed)*(desired-feed);
        last_request=set;
        N rate=mix*c.omega+(1.-mix)*c.near_rate;
        N correction=rate*comp*error_f;
        if(force<c.wall_start && set>0.) {
            N blend=min(1.,force/c.wall_start);
            N search=clamp(2.*correction,-c.seek,c.seek);
            correction=search+(correction-search)*blend;
        }
        if(set<.020 && force<.02)
            correction=clamp(correction,-c.seek,c.seek);
        N v_limit=mix*c.max_speed+(1.-mix)*c.near_speed;
        req_hold=clamp(correction+feed,-v_limit,v_limit);
        elapsed=fast;
        }
        if(++slow>=int(raw_law.force_div)) slow=0;
        N req=req_hold;
        if(u.opening) req=clamp((-point-.00016)*100.,-c.leave,c.leave);
        N prev=move;
        move+=-expm1(-tau*c.approach_hz*elapsed)*(req-move);
        point=clamp(point+move*elapsed,x-c.slew_track,x+c.slew_track);
        N desired_v=c.ff*move;
        N position=c.reference_k*(point-x);
        N drag=c.kd*(desired_v-velocity);
        N assist=c.coulomb+c.traction*force;
        N sign=tanh((move+position/c.kd)/c.friction_speed);
        demand=(u.opening?N(0.):set)+position+drag+c.drag*move+c.guide*x+
                 sign*assist+c.force_direct*error_f;
        demand+=c.inertia_feed*c.mass*clamp((move-prev)/elapsed,-4.,4.);
        N step=clamp(demand/c.newton_A,-c.max_I,c.max_I);
        wanted=clamp(step,wanted-c.slew*elapsed,wanted+c.slew*elapsed);
        want_v=move;
        error=error_f;
        last_f=set;
    }
    N estimate(const Readings& r) {
        return c.load_scale*(N(r.raw)-c.tare-c.temp_gain*N(r.temperature)-
                        c.cross*N(r.side))-c.tip*N(r.accel);
    }
    void outer(const Readings& r,const Intent& u,int tick) {
        phase=1; count(CALL);
        // Encoder difference: integer counts in firmware, so optionally exact.
        // First executed outer update anchors the encoder (the frozen servo
        // uses tick==0, identical when the first update is not delayed).
        const bool first=!anchored;
        if(first) {anchor=r.angle; anchor_raw=r.angle; anchored=true;}
        (void)tick;
        if(kind==0 || !raw_law.exact_angle) x=(N(r.angle)-anchor)*c.mpr;
        else x=N(r.angle-anchor_raw)*c.mpr;
        N elapsed=c.outer*h;
        if(!first) velocity+=c.alpha*((x-previous)/elapsed-velocity);
        previous=x;
        if(r.time_force<0.) {phase=0; return;}
        if(N(r.time_force)>previous_time) {
            N span=valid ? N(r.time_force)-previous_time : elapsed;
            previous_time=r.time_force;
            corrected=estimate(r);
            mean+=-expm1(-tau*c.fc*span)*(corrected-mean);
            valid=true;
        }
        if(valid) shaped(u,elapsed);
        phase=0;
    }
    Power control(const Readings& r,const Intent& u,int tick,Log& z) {
        phase=0; count(CALL);
        if(update==0) pending=raw_law.jitter_ticks ? draw(int(raw_law.jitter_ticks)) : 0;
        // Deadline miss: with probability skip_prob the scheduled outer
        // update is dropped entirely (overloaded shared processor).
        if(update==0 && raw_law.skip_prob>0. && draw(999)<int(raw_law.skip_prob*1000.)) pending=-1;
        if(pending==0) outer(r,u,tick);
        if(pending>=0) --pending;
        if(++update>=int(raw_law.outer)) update=0;
        N electrical;
        if(kind==0 || !raw_law.exact_angle) electrical=N(r.angle)*c.pairs+c.offset;
        else electrical=N(std::fmod(r.angle*raw_law.pairs,tau))+c.offset;
        const VN axis=c.dc?VN{1.,0.}:VN::axis(electrical);
        const VN direct=VN{axis.b,-axis.a};
        const VN phase_i{N(r.phase.a),N(r.phase.b)};
        iq=phase_i.dot(axis);
        N direct_i=phase_i.dot(direct);
        N vibration=0.;
        if(c.dither && !u.opening && valid) {
            N amp=c.dither*clamp((N(u.target)-c.dither_start)/
                                     (c.dither_end-c.dither_start),0.,1.);
            vibration=amp*sin(tau*c.dither_hz*N(tick*dt)+c.dither_rad);
        }
        N set=clamp(wanted+u.correction+vibration,-c.max_I,c.max_I);
        N err=set-iq;
        N limit=c.voltage_limit*(c.dc?1.:1./touch::root3);
        N bus=r.power>1.?N(r.power):c.bus;
        N speed=clamp(velocity,-c.max_speed*2.,c.max_speed*2.)/c.mpr;
        N bemf=c.kt*(c.dc?1.:2./3.)*speed;
        const N gain=min(.36/h,c.current_band*tau);
        N p=c.phase_L*gain;
        N increment=min(.16,h*gain)*c.phase_R;
        N q=c.phase_R*set+p*err+ii+bemf;
        N d=-p*direct_i+id;
        N amp=sqrt(q*q+d*d);
        if(amp>bus*limit) {
            const N factor=bus*limit/amp;
            q*=factor;d*=factor;
            z.saturate=1.;
        } else {
            ii=clamp(ii+increment*err,-.45*bus,.45*bus);
            id=clamp(id-increment*direct_i,-.45*bus,.45*bus);
        }
        z.request=u.target;z.q_adc=D(iq);z.amps=D(set);z.estimated=D(mean);
        z.sensed=r.raw;z.feedback=D(demand);z.encoder=D(x);z.velocity=D(velocity);
        z.desired_x=D(point);z.desired_v=D(want_v);z.raw_angle=r.angle;z.available=valid;
        z.estimate_age=valid ? tick*dt-D(previous_time) : -1.;
        z.shear=r.side;
        const VN out=(axis*q+direct*d)*(1./bus);
        return {{D(out.a),D(out.b)},!valid};
    }
};

// ---------------------------------------------------------------------------
// Supervisor. Runs every 50 us on its own state. Sees the same Readings as
// the servo (shared sensors, possibly faulty) plus the servo's requested
// current. It never sees plant truth. Codes in z.alert:
//  1 learned correction nonfinite   2 learned correction at bound > 50 ms
//  3 force sample stale              4 force sample jump / out of range
//  5 force disagrees with current    6 force above limit (cutoff)
//  7 permission withdrawn            8 current-implied force above limit
//  9 force converter output frozen   10 encoder code frozen
// z.guard: 0 normal, 1 learner disabled, 2 fallback hold, 3 inhibited.
struct Guard {
    const Law& c;
    int state=0,cause=0;
    bool learner_ok=true;
    double residual=0.,at_bound=0.,last_raw=0.,last_time=-1.,disagree=0.;
    double iq_f=0.,hold=0.;
    int same=0;
    std::array<double,512> history{};   // servo wanted, 25.6 ms
    int hpos=0;
    explicit Guard(const Law& law):c(law) {
        require(law.residual_limit>=0. && law.residual_rate>0. && law.force_limit>0. &&
                law.stale_s>0. && law.jump_N>0. && law.agree_N>0. && law.agree_s>0. &&
                law.fallback_I>=0.,"invalid supervisor");
    }
    void latch(int s,int why) {if(s>state) {state=s; if(!cause) cause=why;}}
    double correction(double requested) {
        if(!std::isfinite(requested)) {learner_ok=false; if(!cause) cause=1;}
        if(!learner_ok) {latch(1,0); requested=0.;}
        double want=std::clamp(requested,-c.residual_limit,c.residual_limit);
        double step=c.residual_rate*dt;
        residual=std::clamp(want,residual-step,residual+step);
        // A learner pinned at its bound for 50 ms is treated as failed.
        at_bound=std::fabs(requested)>=c.residual_limit && c.residual_limit>0. ? at_bound+dt : 0.;
        if(at_bound>.050) {learner_ok=false; if(!cause) cause=2;}
        return learner_ok ? residual : (residual=0.);
    }
    // Returns the current override (NaN = no override) and inhibit flag.
    double last_angle=0.,angle_same=0.;
    void observe(const Readings& r,double t,double wanted,bool permitted) {
        history[hpos]=wanted; hpos=(hpos+1)%int(history.size());
        if(!permitted) latch(3,7);
        // A live encoder with >1 LSB of noise changes code within ~1 ms
        // (sim: longest fault-free run 0.8 ms). Optional: enc_stuck_s>0.
        angle_same=(t>0. && r.angle==last_angle) ? angle_same+dt : 0.;
        last_angle=r.angle;
        if(c.enc_stuck_s>0. && angle_same>c.enc_stuck_s) latch(3,10);
        if(r.time_force>=0.) {
            if(t-r.time_force>c.stale_s) latch(2,3);
            if(r.time_force>last_time) {
                if(last_time>=0. && std::fabs(r.raw-last_raw)>c.jump_N) latch(2,4);
                if(r.raw< -.5 || r.raw>1.5*c.force_limit) latch(2,4);
                if(r.raw>c.force_limit) latch(3,6);
                // A live bridge always shows noise; identical codes on
                // stuck_n consecutive fresh samples mean a frozen converter.
                same=(last_time>=0. && r.raw==last_raw) ? same+1 : 0;
                if(c.stuck_n>0. && same>=int(c.stuck_n)) latch(2,9);
                last_raw=r.raw; last_time=r.time_force;
            }
        }
    }
    void current(double iq_meas,double sensed) {
        iq_f+=dt/.005*(iq_meas-iq_f);
        double implied=c.newton_A*iq_f;
        disagree=std::fabs(implied-sensed)>c.agree_N ? disagree+dt : 0.;
        if(disagree>c.agree_s) latch(2,5);
        if(implied>c.implied_limit) latch(3,8);
    }
    double fallback() {
        if(state==2 && hold==0.) {
            // last servo request from ~25 ms before the fault, bounded
            double h=history[hpos];
            hold=std::clamp(h,-c.fallback_I,c.fallback_I);
            if(hold==0.) hold=1e-300;
        }
        return hold;
    }
};

template<class S> struct ECandidate {
    const Program& prog;
    Motor motor;
    Instruments instruments;
    std::unique_ptr<S> servo;
    std::unique_ptr<Guard> gp;
    Guard& guard() {return *gp;}
    int tick=0,tick0=0;
    bool permitted=true;
    double stuck_raw=0.,stuck_time=0.,frozen_angle=0.;
    bool restarted=false;
    Power held{};
    Log heldz{};
    explicit ECandidate(const Program& p)
       :prog(p),motor(p),instruments(p),servo(new S(p.law)),gp(new Guard(p.law)){}
    Readings faulted(Readings r,double t) {
        const Rig& g=prog.r;
        if(t<g.fault_at) {stuck_raw=r.raw; stuck_time=r.time_force; frozen_angle=r.angle; return r;}
        switch(int(g.fault)) {
            case 3: r.raw=stuck_raw; break;                       // value stuck, samples fresh
            case 4: if(r.time_force>=0.) r.raw+=g.fault_size; break; // offset step
            case 5: r.raw=stuck_raw; r.time_force=stuck_time; break; // dropout
            case 7: r.angle=frozen_angle; break;                  // encoder frozen
        }
        return r;
    }
    double injected(double t,double c) const {
        const Rig& g=prog.r;
        if(t<g.fault_at) return c;
        switch(int(g.fault)) {
            case 1: return c+g.fault_size;
            case 2: return std::numeric_limits<double>::quiet_NaN();
            case 6: return c+g.fault_size*(std::sin(tau*200.*t)>=0.?1.:-1.);
        }
        return c;
    }
    bool permission(double t) const {
        const Rig& g=prog.r;
        if(g.fault==8 && t>=g.fault_at) return false;
        if(g.fault==9 && t>=g.fault_at && t<g.fault_at+.050) return false;
        return true;
    }
    Log step(Frame u) {
        Log z{};
        const double t=tick*dt;
        const Law& c=prog.law;
        const bool protect=c.protect!=0.;
        Readings r=faulted(instruments.latest,t);
        double corr=injected(t,u.current);
        bool allowed=permission(t);
        // Manual restart: only an explicit operator event clears a latch.
        if(protect && c.restart_at>=0. && t>=c.restart_at && !restarted && allowed) {
            restarted=true;
            gp.reset(new Guard(c));
            servo.reset(new S(c));
            tick0=tick;   // the new servo re-anchors its encoder
        }
        if(protect) corr=guard().correction(corr);
        const Intent intent{u.target,u.withdraw!=0.,corr};
        // Current loop decimation: the servo runs every inner_div frames and
        // its bridge command is held in between (zero-order hold).
        const int div=int(c.inner_div);
        Power out;
        if(div<=1 || (tick-tick0)%div==0) {out=servo->control(r,intent,tick-tick0,z); held=out; heldz=z;}
        else {out=held; z=heldz;}
        if(protect) {
            Guard& g=guard();
            g.observe(r,t,servo_wanted(),allowed);
            g.current(z.q_adc,g.last_raw);
            if(g.state>=3) out={{0.,0.},true};
            else if(g.state==2) out=hold_current(r,g.fallback(),z);
        } else if(!allowed) out={{0.,0.},true};  // permission is honoured even without guard
        z.guard=guard().state; z.alert=guard().cause; z.learned=corr;
        motor.advance(u,out,z);
        instruments.collect(tick,u,motor,z);
        ++tick;
        return z;
    }
    double servo_wanted() const {return D(servo->wanted);}
    // Fallback: a plain current PI on the independent current sensor that holds
    // a fixed, bounded current. Implemented in double outside any learning.
    double fi=0.;
    Power hold_current(const Readings& r,double amps,Log& z) {
        const Law& c=prog.law;
        double el=r.angle*c.pairs+c.offset;
        Vector axis=c.dc?Vector{1.,0.}:Vector::axis(el);
        double iq=r.phase.dot(axis);
        double err=amps-iq;
        double bus=r.power>1.?r.power:c.bus;
        fi=std::clamp(fi+.05*c.phase_R*err,-.3*bus,.3*bus);
        double q=c.phase_R*amps+fi;
        double lim=.5*bus*c.voltage_limit;
        q=std::clamp(q,-lim,lim);
        z.amps=amps;
        return {(axis*q)*(1./bus),false};
    }
};
}} // namespace study::emb
