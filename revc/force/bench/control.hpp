#pragma once
#include "base.hpp"
#include "sensors.hpp"
#include "travel.hpp"
#include "gravity.hpp"

// Compile the original C function untouched in its own namespace. The
// alternate build uses the previously checked fractional PWM remainder.
namespace original {
#include "../../m4/step.c"
}
namespace carried {
#ifdef FORCE_M4
#include "m4/execute.hpp"
#else
#include "carried.inc"
#endif
}
#ifdef FORCE_CLOCKED
#include "../logic/unit.hpp"
#endif
namespace touch {
struct Drive {
    std::array<double,3> pwm{};
    double q=0., d=0.;
    unsigned stop=0;
    double duty(unsigned cycle,unsigned phase) const {
#ifdef FORCE_CLOCKED
        if(distributed) return commands.at(cycle).at(phase);
#else
        (void)cycle;
#endif
        return pwm[phase];
    }
#ifdef FORCE_CLOCKED
    bool distributed=false;
    std::array<std::array<double,3>,5> commands{};
#endif
};
struct CurrentControl {
    const Loop& c;
#ifdef FORCE_CLOCKED
    Clocked logic;
#endif
#ifdef FORCE_M4
    carried::Cortex thumb{"function.text"};
    inline static unsigned calls=0, peak_instructions=0;
#endif
    original::Settings s{};
    original::History base{};
    double recent=0.;
    float kp=0.,ki=0.;
    carried::History with_carry{};

    explicit CurrentControl(const Loop& tuning) : c(tuning) {
#ifdef FORCE_CLOCKED
        require(c.drive!=0. && whole(c.clarke_center,0,1) && whole(c.nearest,0,1),
                "RTL needs a nonideal current loop and valid input options");
#else
        require(!c.clarke_center && !c.nearest,"these inputs require the clocked adapter");
#endif
        s.span=c.span;
        require(whole(c.physical_adc,0,1) && (!c.physical_adc || c.span==8.),
                "physical ADC calibration");
        s.units=(c.physical_adc ? 3.3/(4096.*.15) : c.span/codes)/c.samples;
        s.kp=c.strength*c.r/std::expm1(dt*c.r/c.l);
        s.ki=c.strength*c.r;
        if(c.voltage>0.) {
            s.ki=0.;
            s.kp=c.r*(c.voltage-1.);
        }
        kp=s.kp; ki=s.ki;
        s.inverse_bus=1./c.bus;
        s.cap_A=c.cap;
        s.n=unsigned(c.samples);
        s.half=4200u/unsigned(c.carrier);
        // The speed input is electrical angle counts accumulated over
        // four frames. Fraction of the motor voltage and rotation to the
        // next voltage centre are independent experiments. Off by default.
        require(c.phase_speed>=0. && c.phase_speed<=1.2 &&
                c.phase_apply>=0. && c.phase_apply<=150.,"rotating voltage");
        if(c.phase_speed || c.phase_apply) {
#ifdef FORCE_CLOCKED
            require(false,"speed feedforward not in this FPGA path");
#endif
            require(c.drive==2 && c.phase_points>=2 && !c.droop && !c.voltage &&
                    c.kt>0. && c.poles>0.,"speed estimator configuration");
            s.ff_V=c.phase_speed*2./3.*c.kt*tau/(65536.*c.poles*4.*dt);
            s.predict=c.phase_apply*1.e-6/(4.*dt);
        }
        for(int j=0;j<4096;++j) s.sine[j]=short(std::lround(std::sin(tau*j/4096.)*32767.));
#ifdef FORCE_M4
        require(c.drive==2. && c.droop==0. && c.voltage==0. && c.initial==0.,
                "M4 loop needs fixed gains, no preload, pulse carry");
        carried::Settings cfg;
        static_assert(sizeof(cfg)==sizeof(s));
        std::memcpy(&cfg,&s,sizeof(cfg));
        thumb.setup(cfg);
#endif
    }

    original::Measurements prepare(const CurrentSense& adc, unsigned epoch,
                                    double amps, double position) const {
        original::Measurements in{};
        in.sequence = epoch+1;
        in.enable = 1;
        in.ready = 31;
        double a = std::remainder(c.poles*position+c.origin,tau);
        in.angle = unsigned(std::lround(a*(65536./tau)))&65535u;
        in.request_uA = int(std::lround(amps*1.e6));
        adc.take(in);
        return in;
    }

    Drive execute(const original::Measurements& in, double blend=0.) {
        float& stored=c.drive==2. ? with_carry.q_i : base.q_i;
        const float before=stored;
        const double last_success=recent;
        if(c.droop) {
            // Move the target voltage on a CHANGE in requested current.
            // Keep the integral state continuous as the gains change.
            // Restore that state below if the modulator had to clip.
            double a=c.droop*clamp(blend,0.,1.);
            double demand=clamp(in.request_uA*1.e-6,-c.cap,c.cap);
            s.kp=kp+a*(c.r*(c.resist-1.)-kp);
            s.ki=ki+a*(c.r*tau*c.current_corner*dt-ki);
            stored=before+a*c.r*(demand-recent);
            recent=demand;
        }
        if(c.voltage>0.) {
            // Replace only the PI law with a voltage command. The motor's
            // opposing voltage reduces current during forward motion. The
            // same ADC, cross-checks, limits and modulator still execute.
            double request=clamp(1.e-6*in.request_uA,-c.cap,c.cap);
            base.q_i=with_carry.q_i=float(c.r*request);
        }
        original::Result result{};
        if(c.drive==2.) {
            carried::Settings cfg;
            carried::Measurements input;
            carried::Result r{};
            static_assert(sizeof(cfg)==sizeof(s) && sizeof(input)==sizeof(in)
                          && sizeof(result)==sizeof(r));
            std::memcpy(&cfg,&s,sizeof(cfg));
            std::memcpy(&input,&in,sizeof(input));
#ifdef FORCE_M4
            unsigned used=thumb.compare(cfg,input,with_carry,r);
            ++calls;
            peak_instructions=std::max(peak_instructions,used);
#else
            carried::current_step(&cfg,&input,&with_carry,&r);
#endif
            std::memcpy(&result,&r,sizeof(result));
        } else {
            original::current_step(&s,&in,&base,&result);
        }
        if(c.droop) {
            double high=max(result.vu,max(result.vv,result.vw));
            double low=min(result.vu,min(result.vv,result.vw));
            if(result.stop || high-low>=.84-2.e-7) {
                // Do not subtract an unapplied target after saturation.
                stored=before;
                recent=last_success;
            }
        }
        Drive out;
        out.stop = result.stop;
        out.d=result.d;
        out.q=result.q;
        for(int j=0;j<3;++j) out.pwm[j]=double(result.pulse[j])/s.half;
#ifdef FORCE_CLOCKED
        // Keep the original input fault detector for an equal comparison.
        // In the alternate binary only RTL outputs can drive the plant.
        logic.run(c,s,in,out);
#endif
        return out;
    }
};

inline double alpha(double time) {return time>0. ? -std::expm1(-dt/time) : 1.;}

// This task only sees the desired force, the encoder, a transmitted
// force reading and its own history. Physical parameters stay in World.
struct Feedback {
    const Loop& c;
    Map table;
    Planner travel;
    BaseMotion support;
    double current=0., trim=0., est=0., memory=0., orientation=0., last=0.;
    double old_angle=0., position=0., velocity=0., first=0., braking=0.;
    double last_force=0., previous_q=0.;
    double correction=0., filtered=0., slope=0., slow=0., drift=0.;
    double opening=0., approach=0., extra_speed=0.;
    double follow=0., yielding=0., baseline_x=0., baseline_d=0.;
    double gain=0., smooth_force=0., force_slope=0., inferred_speed=0.;
    const double fast, track;
    const double a_angle, a_force, obs, lead, a_slow, a_drift, a_yield;
    unsigned next=0;
    std::array<double,129> queue{};
    Feedback(const Loop& controller, Map learned)
        : c(controller), table(learned), travel(c), support(c), est(c.initial),
          fast(alpha(1./(tau*c.rate_cutoff))), track(alpha(c.rate_slew)),
          a_angle(alpha(c.smoothing)), a_force(alpha(1./(tau*c.force_hz))),
          obs(alpha(1./(tau*c.bandwidth))), lead(alpha(1./(tau*c.rate_hz))), a_slow(alpha(1./(tau*c.boost_hz))),
          a_drift(c.follow_hz ? alpha(1./(tau*c.follow_hz)) : 0.), a_yield(alpha(c.follow_time)) {
        queue.fill(c.initial/c.factor);
    }
    double gate(bool valid) {
        // Continuous motion under constant load can indicate creep.
        // Pressure alone is ambiguous. Estimate recent motion, with
        // the option of subtracting expected elastic travel.
        if(c.follow_gate==2.)
            return clamp((travel.scale-c.follow_compliance)*10.,0.,1.);
        double d=c.follow_gate==3. ? travel.length(max(0.,est),true) : 0.;
        if(!valid || est<=c.follow_above || abs(travel.speed)>.25*c.plan_pause) {
            baseline_x=position;
            baseline_d=d;
            yielding=0.;
            return 0.;
        }
        double dx=position-baseline_x;
        double dd=d-baseline_d;
        baseline_x+=a_yield*dx;
        baseline_d+=a_yield*dd;
        yielding+=a_yield*(dx-travel.scale*dd-yielding);
        return clamp(abs(yielding)/c.follow_motion-.5,0.,1.);
    }
    void assist(double force, bool good) {
        double delta=fast*(force-smooth_force);
        smooth_force+=delta;
        force_slope+=fast*(delta/dt-force_slope);
        const double high=clamp(est/c.rate_min-1.,0.,1.);
        const double pressure=min(40.,max(c.rate_min,est));
        // Local compliance comes from the estimated transmission and
        // the coefficient learned during the squeeze. The first term
        // is the derivative of the nominal spring deflection. Ignore
        // further face compression once the stronger support engages.
        double slope=1./std::sqrt(360000.+1600000.*pressure)+.5*c.plan_surface/std::sqrt(pressure);
        double speed=force_slope*travel.scale*slope*c.rate_scale;
        if(c.rate_limit && travel.scale*slope*c.rate_scale>c.rate_limit)
            speed=force_slope*c.rate_limit;
        inferred_speed=clamp(speed,-c.rate_max,c.rate_max);
        double active=max(0.,1.-abs(travel.speed)/c.rate_motion);
        if(c.rate_creep)
            active*=clamp(1.5-abs(yielding)/c.rate_creep,0.,1.);
        double ask=c.rate_share*active*high;
        gain+=track*(ask-gain);
        // Disengage rapidly upon withdrawal, loss of the force
        // reading or planned acceleration. Do not amplify a stale
        // slope during the next contact.
        gain=good ? min(gain,c.rate_share*high*min(1.,4.*active)) : 0.;
    }
    void observe(double force, bool valid) {
        if(!next) {
            old_angle=last;
            position=last/c.kinematic;
            last_force=est;
        }
        double speed=(last-old_angle)/(c.kinematic*dt);
        old_angle=last;
        if(c.damper==2. || c.damper==4.) {
            // Two or three identical real poles at zero nominal drag.
            // Predict by measured impulse, then correct position and drift.
            double effort=c.factor*(previous_q-trim);
            double dv=dt*(effort-c.portion*(valid ? force : est)-c.drag*velocity)/c.mass;
            dv+=correction*dt;
            if(!next) dv=0.;
            position+=dt*(velocity+.5*dv);
            double error=last/c.kinematic-position;
            if(c.damper==2.) {
                position+=obs*(2.-obs)*error;
                velocity+=dv+obs*obs*error/dt;
            } else {
                // Constant hidden acceleration should never produce a
                // nonzero steady velocity at a stationary position.
                position+=obs*(3.-obs*(3.-obs))*error;
                velocity+=dv+1.5*obs*obs*(2.-obs)*error/dt;
                correction+=obs*obs*obs*error/(dt*dt);
            }
        } else if(c.damper==1.) {
            first+=obs*(speed-first);
            velocity+=obs*(first-velocity);
        } else if(c.damper==3.) {
            speed=(est-last_force)/dt;
            first+=obs*(speed-first);
            velocity+=obs*(first-velocity);
        }
        last_force=est;
        braking=c.damping*velocity;
        if(c.lead>0. && valid) {
            double delta=lead*(force-filtered);
            filtered+=delta;
            slope+=lead*(delta/dt-slope);
            braking+=c.lead*slope;
        }
    }
    double apply(double request, double raw, double newton, bool valid, double transient=0., bool withdraw=false,
                 double search_scale=0.,double forecast=1.e5,double compression=-1.) {
        double speed_limit=transient ? transient : c.velocity_limit;
        if(!next) orientation=last=raw;
        last += std::remainder(raw-last,tau);
        orientation += a_angle*(last-orientation);
        if(valid) est += a_force*(newton-est);
        double previous=position;
        observe(newton,valid);
        if(!next) opening=position;
        double map_angle = c.tracked ? c.kinematic*(position+c.aim*velocity) : orientation;
        trim = c.cog*table(map_angle);
        double desired = request-braking;
        if(c.command==3.) {
            // Shift a virtual spring in response to the measured pressure.
            // Actual motion unwinds the spring, even during sensor delay.
            if(c.plan) travel.apply(request,valid && !withdraw,est,position,min(speed_limit,forecast),compression);
            double integral=c.integrate, direct=c.push;
            if(c.rate_share) {
                assist(newton,valid && !withdraw);
                double change=gain*c.damping*(inferred_speed-velocity);
                if(c.hold_i) {
                    double a=gain/c.rate_share;
                    integral+=a*(c.hold_i-integral);
                    direct+=a*(c.hold_p-direct);
                    change+=a*(c.hold_b-c.damping)*(velocity+gain*(inferred_speed-velocity));
                }
                braking+=change;
                desired-=change;
            }
            double error=valid ? (c.plan ? travel.match : request)-est : 0.;
            double rate=integral*error;
            if(speed_limit) {
                double limit=c.anchor*speed_limit;
                rate=clamp(rate,-limit,limit);
            }
            double push=rate*direct/integral;
            if(c.soften) desired=est+rate/integral-braking;
            if(c.boost) {
                // Boost pressure errors that persist, retaining only
                // a small bounded contribution from a large command.
                slow+=a_slow*(clamp(error,-c.boost_error,c.boost_error)-slow);
                double gain=c.boost_below ? clamp(2.-abs(est)/c.boost_below,0.,1.) : 1.;
                rate+=gain*c.boost*integral*slow;
                if(speed_limit) {
                    double limit=c.anchor*speed_limit;
                    rate=clamp(rate,-limit,limit);
                }
            }
            double retreat=next ? c.anchor*(position-previous) : 0.;
            if(c.follow_hz) {
                double limit=c.anchor*c.follow_speed;
                drift=clamp(drift+a_drift*(retreat/dt-c.anchor*support.speed-drift),-limit,limit);
                double share=c.follow_above ? clamp(abs(est)/c.follow_above-1.,0.,1.) : 1.;
                if(c.plan_pause) share*=max(0.,1.-abs(travel.speed)/c.plan_pause);
                if(c.follow_gate) share*=gate(valid && !withdraw);
                follow=withdraw ? 0. : c.follow_share*share;
                rate+=(1.-gain*c.rate_stroke)*follow*drift;
                if(speed_limit) {
                    double max_rate=c.anchor*speed_limit;
                    rate=clamp(rate,-max_rate,max_rate);
                }
            }
            // A zero-pressure target does not guarantee separation.
            // Withdrawal shifts the virtual anchor to its original encoder
            // reading minus clearance. It never reads the physical gap.
            extra_speed=0.;
            if(withdraw) {
                const double reference=previous+memory/c.anchor;
                double distance=opening-c.clearance+support.offset-reference;
                extra_speed=clamp(tau*c.return_hz*distance,-c.retreat,c.retreat);
                rate=c.anchor*extra_speed;
                drift=slow=approach=push=0.;
                desired=-braking;
            } else if(c.seek && valid) {
                double delta=clamp(error/(search_scale ? search_scale : c.seek_scale),-1.,1.);
                approach+=alpha(1./(tau*c.seek_hz))*(delta-approach);
                if(request>0. && request<=c.seek_below) {
                    double allowed=min(speed_limit,c.seek);
                    double v=rate/c.anchor;
                    // Accelerate the reference in free space without
                    // increasing pressure feedback in the inner loops.
                    extra_speed=max(0.,approach*allowed-max(v,0.));
                    rate+=c.anchor*extra_speed;
                }
            }
            if(c.plan) {
                double max_rate=c.anchor*speed_limit;
                // The pressure-derived motion excludes carried load.
                // Compensate only its angular complement. Bound the
                // full commanded travel rate, including compensation.
                double shift=support.speed*(1.-gain*c.rate_stroke);
                rate=clamp(rate+c.anchor*travel.speed+c.anchor*shift,-max_rate,max_rate);
                desired+=c.plan_drag*c.damping*travel.speed;
            }
            if(c.rate_share)
                retreat+=gain*c.rate_stroke*(dt*c.anchor*inferred_speed-retreat);
            double next_force=memory-retreat+dt*rate;
            double available=c.cap*c.factor;
            if(c.effort_limit) available=min(available,c.effort_limit);
            desired+=support.force+(1.-gain)*c.damping*support.speed;
            double limited=desired+push+next_force+c.factor*trim;
            if(abs(limited)>c.cap*c.factor && limited*rate>0.) next_force-=dt*rate;
            memory=clamp(next_force,-available,available);
            desired+=memory+push;
        } else if(c.command!=0. && valid) {
            double err = request-est;
            double rate = c.integrate*err;
            double dynamic = 0.;
            if(c.command==2.) {
                // Do not integrate the impulse needed to move the finger
                // as if it were a sustained force bias. Estimate the unknown
                // opposing force from momentum without differentiating v.
                double w=c.integrate/(1.+c.push);
                rate-=c.balance_fraction*w*(braking+(c.drag-w*c.mass)*velocity);
                dynamic=c.balance_fraction*w*c.mass*velocity;
            }
            double tentative = memory+dt*rate;
            double limited = (desired+c.push*err+tentative-dynamic)/c.factor+trim;
            if(abs(limited)<=c.cap || limited*rate<0.) memory=tentative;
            desired += c.push*err+memory-dynamic;
        }
        double output = clamp(desired/c.factor+trim,-c.cap,c.cap);
        queue[next%129] = output;
        current = queue[(next+129-unsigned(c.delay))%129];
        ++next;
        return current;
    }
};
} // namespace touch
