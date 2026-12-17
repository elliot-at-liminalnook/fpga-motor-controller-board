#pragma once
#include "pulse.hpp"

namespace study {
struct Power {
    // Bridge request is expressed as fractions of bus voltage. Brushed
    // motors request signed PWM duty, brushless request three phases.
    Vector request{};
    bool inhibited=false;
};

struct Motor {
    World w;  // A private copy. The pad stiffness changes under side load.
    const double cushion=w.face_stiff;
    double history=0.;
    const Rig& r;
    const bool dc;
    const int carrier,refine,ticks;
    const double h,ratio,mass,R,phase,step,pad_k;
    const touch::Relax rc;
    touch::Pad object;
    touch::Joint link;
    double x=0.,speed=0.;
    Vector amps{},measured{};
    double heat=0.,loss=0.,work=0.,draw=0.,start=0.,last=0.,cog=0.;
    double copper=0.,budget=0.;
    bool halt=false,first=true,buckled=false;
    int code=0;
    explicit Motor(const Program& p)
        : w(p.w),r(p.r),dc(bool(r.brushed)),carrier(int(r.carrier)),
          refine(int(w.refine)),ticks(carrier*refine),
          h(dt/ticks),ratio(w.ratio/w.radius),mass(w.inertia*sq(ratio)),
          R(w.r+w.feed),phase(dc?1.:1.5),step(h*R/w.l),pad_k(w.face_spring),rc(step),
          object(w,h),link(w,h,mass+w.load_mass),x(w.x0),speed(w.v0) {
        require(w.face_mass>0. && link.split && !w.under_mass &&
                !w.common_mass && !w.rim && !w.voice && !w.switched,
                "unsupported motor mechanics");
        require(!w.beam_k || (w.beam_k>0. && w.beam_b>=0. && w.tip_mass>0. &&
                w.tip_mass<w.load_mass),"unsupported bridge mass");
        require(whole(r.carrier,1,32) && whole(w.refine,1,24) && w.ratio>0. &&
                w.radius>0. && mass>0. && w.load_mass>0. && w.kt>0. &&
                w.bus>0. && w.r>0. && w.l>0. && w.feed>=0. && r.detent>0. &&
                r.steps>1 && whole(r.brushed,0,1) && r.hold_limit>0. &&
                r.threshold>r.hold_limit && r.heat_j>0. && w.pre>=0. &&
                (!w.pre || (w.dry>0. && w.hard_share>=0. && w.hard_share<1.)),
                "invalid motor or elastic friction");
    }
    Motor(const Motor&)=delete; // The suspension owns references to w.
    void side(double load,double at) {
        if(w.beam_k) {
            auto& s=link.section;
            double before=s.work;
            s.set(at,load,link.y-link.foot,true);
            work+=s.work-before;
        }
        if(r.axial_gain) {
            // Total potential includes tension times shortening of the
            // floating guide. Keep the old stiffness energy out of work.
            double kp=pad_k+r.axial_gain*load;
            if((r.compressive_limit && load<-r.compressive_limit) || kp<=0.) {
                buckled=true;
                trip(3);
            }
            if(!buckled) {
                double pos=(w.beam_k ? link.foot : link.y)-link.face.z;
                work+=.5*(w.face_spring-kp)*sq(pos);
                w.face_spring=kp;
            }
        }
    }
    void trip(int cause) {
        if(!code) code=cause;
        halt=true;
    }
    double angle() const {return w.theta+x*ratio;}
    double energy(double surface) const {
        return .5*(mass*sq(speed)+phase*w.l*amps.norm2())+link.energy(x)+
               object.energy(link.face.z-surface)+
               r.harmonic*std::cos(r.detent*angle()+r.cog_phase)/(ratio*r.detent);
    }
    // In the AC case include dead-time error and a centered duty counter.
    // No detailed semiconductor model is implied. Brushed recirculation
    // uses a shorted bridge during the off segment of each pulse.
    Vector quantize(Vector duty,double bus) const {
        auto digital=[&](double x){
            return std::round(clamp(x,0.,1.)*r.steps)/r.steps;
        };
        if(dc) return {std::copysign(digital(abs(duty.a)),duty.a),0.};
        auto v=duty.phases();
        auto i=amps.phases();
        double shift=.5-.5*(*std::min_element(v.begin(),v.end())+
                             *std::max_element(v.begin(),v.end()));
        for(int j=0;j<3;++j) v[j]=bus*(digital(v[j]+shift)-
                   r.gate_loss*clamp(i[j]/.025,-1.,1.));
        return Vector::neutral(v[0],v[1],v[2]);
    }

    void advance(const Frame& u,const Power& input,Log& z) {
        require(u.supply>=0. && u.supply<=2. && !u.spin && !u.spin_rate &&
                !u.smooth_wall && !u.voice_V && !u.voice_fault,
                "unsupported imposed motion");
        if(first) {
            start=energy(u.surface);
            first=false;
        } else if(last!=u.surface) work+=energy(last)-energy(u.surface);
        last=u.surface+u.surface_inc;
        // Sensitivity model only. A loaded backing relaxes over 150 ms,
        // recovers unloaded over 1 s. Account for imposed stiffness work.
        if(r.softening) {
            require(r.softening>0. && r.softening<1.,"backing loss");
            double d=(w.beam_k?link.foot:link.y)-link.face.z;
            double before=link.face.stored(d);
            bool loaded=d>w.face_knee;
            history+=dt*((loaded?1.:0.)-history)/(loaded?.15:1.);
            w.face_stiff=cushion*(1.-r.softening*history);
            work+=before-link.face.stored(d);
        }
        link.surface_rate=u.surface_inc*fs;
        z.least=1e12;
        measured={};
        double bus=w.bus*u.supply;
        Vector raw=quantize(input.request,bus);
        z.voltage=dc ? raw.a*bus : std::sqrt(raw.norm2());
        const double load=u.external+r.return_bias+
                          (w.load_mass-(w.beam_k?w.tip_mass:0.))*u.base_accel;
        link.on_face=w.face_mass*u.base_accel;
        if(w.beam_k) link.foot_load=w.tip_mass*u.base_accel;
        for(int k=0;k<ticks;++k) {
            const double frac=(k+.5)/ticks;
            if(r.axial_gain||w.beam_k)
                side(u.tangent+u.tangent_inc*frac,u.offset_mm+u.offset_inc*frac);
            const bool disabled=halt||input.inhibited;
            const double pole=w.theta+ratio*(x+.5*h*speed);
            const double el=pole*w.poles+w.commutation;
            const Vector axis=dc?Vector{1.,0.}:Vector::axis(el);
            const double gain=ratio*w.kt*(1.+w.ripple*std::cos(w.phase+
                                  (dc ? 3.*pole : 6.*el)));
            const double section=disabled ? 0.:raw.a;
            const double volts=std::copysign(bus,section);
            const Vector drive=disabled || dc ? Vector{} : raw;
            const Pulse pulse(step,volts/R,dc ? abs(section) : 0.,k%refine,refine);
            const Vector no_emf=drive*(1./R)-amps;
            const Vector free=amps+no_emf*rc.mean+Vector{pulse.mean,0.};
            const double force=gain*axis.dot(free);
            const double damping=sq(gain)*rc.mean/(R*phase);
            cog=r.harmonic*std::sin(r.detent*pole+r.cog_phase);
            const double wall=u.surface+u.surface_inc*((k+.5)/ticks);
            double actual=0.;
            const auto movement=link.advance(x,speed,force+cog,damping,load,0.,
                                             actual,loss,work,object,wall);
            double v=movement.mean, emf=gain*v/phase;
            const Vector moving=no_emf-axis*(emf/R);
            Vector avg=free-axis*(emf*rc.mean/R);
            double integral=0.;
            if(dc) {
                const auto trace=pulse.apply(amps.a,emf/R);
                integral=h*trace.ms;
                draw+=h*R*trace.dc;
                amps={trace.last,0.};
                z.max_amp=max(z.max_amp,trace.peak);
            } else {
                integral=h*phase*(amps.norm2()+2.*rc.mean*amps.dot(moving)+
                                  rc.square*moving.norm2());
                draw+=h*phase*drive.dot(avg);
                amps=amps+moving*rc.end;
                for(double a:amps.phases()) z.max_amp=max(z.max_amp,abs(a));
            }
            double hJ=w.r*max(0.,integral);
            heat+=hJ;
            loss+=w.feed*max(0.,integral);
            budget=max(0.,budget+hJ-h*w.r*phase*sq(r.hold_limit));
            if(z.max_amp>r.threshold) trip(1);
            if(budget>r.heat_j) trip(2);
            measured=measured+avg*(1./ticks);
            x+=h*v;
            speed=movement.end;
            z.actual+=actual/ticks;
            z.peak=max(z.peak,actual);
            z.least=min(z.least,actual);
            const double bridge=w.beam_k ? link.strain : link.face.transfer+
                       r.sensor_mass*(link.acceleration+u.base_accel);
            z.bridge+=bridge/ticks;
            z.surface_stage+=link.face.transfer/ticks;
            z.behind+=(w.beam_k ? link.beam_force : bridge)/ticks;
            if(w.beam_k && abs(link.beam_force)>r.sensor_range) z.over=1.;
            z.joint+=link.transfer/ticks;
            z.resistance+=link.friction/ticks;
            z.q+=axis.dot(avg)/ticks;
            z.torque+=gain*axis.dot(avg)/ratio/ticks;
        }
        z.digital=code;
        z.x=x; z.v=speed; z.finger=link.face.z; z.speed=link.face.speed;
        z.carrier=link.y;z.carrier_speed=link.u;
        z.heat=heat;z.source=draw;z.loss=loss;z.work=work;
        z.energy=energy(last)-start;
        z.margin=r.heat_j-budget;
        z.foot=w.beam_k ? link.foot : link.y;
        z.bend=z.foot-link.face.z;
        z.elastic=w.face_spring;
        z.stable=!buckled;
        z.shift=.5*r.axial_gain*sq(z.bend);
    }
};
} // namespace study
