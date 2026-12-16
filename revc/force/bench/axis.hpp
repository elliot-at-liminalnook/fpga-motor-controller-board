#pragma once
#include "physics.hpp"
#include "distal.hpp"
#include "repeat.hpp"
#include "fine.hpp"
#include "alignment.hpp"
#include <cstdio>

namespace touch {
template<class T> T unpack(const double* data, int count) {
    static_assert(std::is_trivially_copyable<T>::value);
    require(count==int(sizeof(T)/sizeof(double)), "input schema mismatch");
    for(int i=0;i<count;++i) require(std::isfinite(data[i]),"invalid input");
    T result;
    std::memcpy(&result,data,sizeof(result));
    return result;
}

// One stateful axis. Each call consumes only the deliveries available
// at the current boundary and returns quantities from the completed frame.
struct Axis {
    const World& w;
    const Loop& c;
    Plant p;
    Encoder encoder;
    CurrentSense adc;
    PadSense pad;
    ForceFit fit;
    Distal distal;
    Feedback control;
    CurrentControl inner;
    Repeat repeat;
    Fine fine;
    Alignment align;
    Tracking track;
    double was_surface=0.,surface_work=0.;
    static double path(const Frame& u,double s) {
        if(s>=1.) return u.surface_inc;
        // Quintic Hermite. Derivatives are with respect to frame phase.
        double v=dt*u.surface_v0, a=.5*dt*dt*u.surface_a0;
        double x=u.surface_inc-v-a, dx=dt*u.surface_v1-v-2.*a,
               ddx=dt*dt*u.surface_a1-2.*a;
        double b=10.*x-4.*dx+.5*ddx,c=-15.*x+7.*dx-ddx,d=6.*x-3.*dx+.5*ddx;
        return s*(v+s*(a+s*(b+s*(c+s*d))));
    }
    unsigned stopped=0;
    int frames=0;

    Axis(const World& world,const Loop& law,Map magnet,Map potential,Map learned)
       : w(world), c(law), p(w,c,magnet,potential), encoder(w),
         adc(w,c,p.i,p.h), pad(w,c), fit(c), distal(w,c,p.h), control(c,learned), inner(c), repeat(c), fine(c), align(c),track(c) {
        require(!c.fine_gain || w.voice,"second actuator missing");
    }
    Axis(const Axis&)=delete;
    Trace step(Frame u,double transient=0.,double search_scale=0.,double forecast=1.e5,
               double compression=-1.) {
        int j=frames++;
        adc.receiver.begin();
        require(abs(u.target)<1.e5 && abs(u.current)<1000.
             && u.supply>=0. && u.supply<5. && abs(u.external)<1.e5, "test command");
        require(whole(u.withdraw,0,1) && (!u.withdraw || (c.retreat>0. && u.target==0.)),
                "withdrawal needs explicit zero target and rate");
        auto& section=p.joint.section;
        double prior=section.work;
        section.set(u.offset_mm,u.tangent,p.joint.y-p.joint.foot,j!=0);
        p.work+=section.work-prior;
        if(!j) p.baseline=p.energy(u.surface);
        else if(was_surface!=u.surface) p.work+=p.energy(was_surface)-p.energy(u.surface);
        require(whole(u.smooth_wall,0,1) &&
             ((u.smooth_wall || u.surface_inc) ? w.face_mass>0. : true) &&
             (u.smooth_wall || !(u.surface_v0 || u.surface_v1 || u.surface_a0 || u.surface_a1)),
             "continuous motion needs a contact face");
        double offset=0.;
        was_surface=u.surface+u.surface_inc;
        p.joint.surface_rate=u.surface_inc*fs;

        // Read prior deliveries before any physics for this interval.
        double angle=encoder.read(j,p.angle(),p.i.a);
        double sensed=pad.value;
        control.support.update(u.reference_a,u.target);
        require(abs(u.temperature)<200. && abs(u.thermometer)<200.,"bridge temperature");
        double calibrated=fit.observe(sensed,u.thermometer,pad.samples>0);
        require(abs(u.side_read)<100.,"shear observation");
        double adjust=pad.samples ? side_correction(c,calibrated,u.side_read) : 0.;
        require(whole(u.omit,0,1) && abs(u.foot_extra)<=1000., "motion in test input");
        double corrected=distal.observe(j*dt,calibrated+adjust,control.support.correction);
        double addition=repeat.adjust(u.repeat,u.target,corrected,
            pad.samples>0 && !stopped && (!c.belief || distal.ready) && !u.withdraw);
        require(!u.fine || !(u.repeat || u.voice_V || compression>=0.),"conflicting trim modes");
        double fine_drive=fine.execute(u.fine,u.target,corrected,control.last/c.kinematic,
                    pad.samples>0 && !stopped && (!c.belief || distal.ready) && !u.withdraw);
        if(fine.ready) compression=fine.zero+c.fine_plan*(u.target-fine.zero);
        double amps=control.apply(u.target+addition,angle,corrected,pad.samples>0,transient,u.withdraw!=0.,search_scale,forecast,compression)+u.current;
        require(std::isfinite(amps) && abs(amps)<2000., "current request");
        Drive drive{};
        double used=align.observe(c,control.orientation,encoder.delivered);
        bool clear=stopped || u.withdraw || align.fault;
        double sent=track.issue(c,amps,clear);
        if(!p.ideal) {
            auto packet=inner.prepare(adc,j,sent,used);
            if(align.fault)packet.enable=0;
            drive=inner.execute(packet,c.droop ? control.gain/c.rate_share : 0.);
        }
        control.previous_q = p.ideal ? control.current : drive.q;
        stopped |= drive.stop;
        track.close(drive.q,clear || stopped);
        auto& voice=p.joint.voice;
        require((voice.type && !u.base_accel && !u.spin && !u.spin_rate)
             || (!voice.type && !u.voice_V && !u.voice_fault),"secondary base motion or missing drive");
        require(abs(u.voice_V)<=12. && abs(u.voice_fault)<=12.,"secondary input range");
        double aux=stopped || u.withdraw ? 0. : u.voice_V+fine_drive;
        voice.u=voice.applied(aux,u.voice_fault);
        double aux_force=0.;
        double bus=w.bus*u.supply;
        Vector voltage=Vector::neutral(drive.pwm[0],drive.pwm[1],drive.pwm[2])*bus;
        // A digital stop withdraws the simulated command. This averaged
        // model uses zero line voltage on trip. Post-trip traces do not
        // predict the behavior of an open bridge or sliding load.
        int steps=int(c.samples*w.refine);
        p.largest=0.;
        if(p.edges.active) p.edges.begin(drive);
        double minimum=1.e20, free_fraction=0.;
        double peak=0., mean=0., charge=0., joint=0., dry=0., stopped_time=0., layer=0.;
        require(abs(u.base_accel)<=1000. && abs(u.reference_a)<=1000.,"base motion");
        require(abs(u.spin)<1000.,"turn rate");
        require(abs(u.spin_rate)<1.e5,"angular acceleration");
        // A linked return mass travels -r times the carrier motion.
        // Its base offset contributes with the opposite virtual work.
        double through=0., premass=0., influence=0.;
        double bridge=0., apparent=0., dead_load=0., guide=0., face_mean=0.;
        auto& rim=p.joint.rim;
        rim.moment=rim.peak=rim.excursion=0.;
        rim.strain=rim.thrust=0.;
        require(!w.rim || !(u.tangent || u.tangent_inc || u.offset_inc || u.spin || u.spin_rate),
            "rim uses fixed normal contact");
        face_mean=.5*rim.point();
        const double change=(sq(u.spin)*w.counter_dx+u.spin_rate*w.counter_dy)/(1.+w.counter_arm);
        const double resistance=u.external+(w.load_mass-w.opposed)*u.base_accel+w.opposed*change;
        for(int k=0;k<steps;++k) {
            if(u.tangent_inc || u.offset_inc) {
                const double old=section.work, part=(k+.5)/steps;
                section.set(u.offset_mm+part*u.offset_inc,u.tangent+part*u.tangent_inc,
                    p.joint.y-p.joint.foot,true);
                p.work+=section.work-old;
            }
            double delta=sq(u.spin)*p.joint.y;
            p.joint.on_face=p.joint.shear_x+w.face_mass*(u.base_accel-sq(u.spin)*p.joint.face.z);
            double back=resistance-w.load_mass*delta;
            if(w.beam_k) {
                back-=w.tip_mass*(u.base_accel-delta);
                p.joint.foot_load=w.tip_mass*(u.base_accel-sq(u.spin)*p.joint.foot);
            }
            const double gravity=p.joint.foot_load;
            if(w.under_mass) {
                const double under=u.base_accel-sq(u.spin)*p.joint.under.z;
                p.joint.on_under=w.under_mass*under+w.common_mass*(u.base_accel-sq(u.spin)*p.joint.foot);
                p.joint.foot_load+=w.common_mass*under;
            } else if(w.common_mass) {
                p.joint.on_face+=w.common_mass*(u.base_accel-sq(u.spin)*p.joint.foot);
                p.joint.foot_load+=w.common_mass*(u.base_accel-sq(u.spin)*p.joint.face.z);
            }
            const double before=p.joint.heel;
            double wall=u.surface+u.surface_inc*((k+.5)/steps);
            if(u.smooth_wall) {
                double z=path(u,double(k+1)/steps);
                p.joint.surface_rate=(z-offset)/p.h;
                wall=u.surface+.5*(offset+z);
                offset=z;
            }
            p.advance(voltage,bus,clamp(amps,-c.cap,c.cap),wall,back,
                      adc,k%int(w.refine),k);
            if(voice.type) aux_force+=(voice.type==4 || voice.type==6 || voice.type==7) ? voice.force.cap : voice.force.y;
            surface_work+=p.actual*p.joint.surface_rate*p.h;
            face_mean+=rim.point()*((k+1==steps) ? .5 : 1.);
            double t=j*dt+(k+1)*p.h;
            if(w.foot_rate) {
                const double specific=(p.joint.heel-before)/p.h+gravity/w.tip_mass;
                distal.clock(t,p.h,specific+u.foot_extra,u.omit);
            }
            double base=w.face_mass ? p.joint.face.transfer : p.actual;
            layer+=base;
            double counter=w.opposed_tip*(u.base_accel-change);
            double reading=w.beam_k ? p.joint.strain : w.sense_link ? p.joint.transfer
                : base+w.tip_mass*(p.joint.acceleration+(u.base_accel-delta))-counter+w.guide_read*p.joint.guide;
            guide+=p.joint.guide;
            through+=p.joint.beam_force;
            premass+=p.joint.foot_load;
            dead_load+=w.beam_k ? p.joint.on_face-p.joint.shear_x+p.joint.foot_load+p.joint.on_under : w.sense_link ? resistance-u.external-w.load_mass*delta+p.joint.on_face
                : p.joint.on_face+w.tip_mass*(u.base_accel-delta)-counter;
            apparent+=u.base_accel-delta;
            bridge+=reading;
            double bias=(section.x || section.q) ? section.error(reading) : 0.;
            influence+=bias;
            if(w.beam_k) pad.overload|=abs(p.joint.beam_force)>w.range_N;
            pad.clock(t,p.h,reading+bias,u.fault,u.temperature);
            joint+=p.joint.transfer;
            dry+=p.joint.friction;
            stopped_time+=p.joint.stick;
            mean+=p.actual;
            peak=max(peak,p.actual);
            minimum=min(minimum,p.actual);
            if(!p.actual) free_fraction+=1.;
            charge+=p.q;
        }
        Trace y{};
        if(p.edges.active) {
            const auto& e=p.edges;
            e.verify();
            y.close_samples=e.near;
            y.edge_margin_ns=e.closest*1.e9;
            y.charge_J=e.charge;
            y.diode_J=e.diode;
            y.field_J=e.motor.field();
            y.current_pp=e.high-e.low;
        }
        y.frozen_inputs=adc.receiver.during; y.over_range=adc.receiver.outside;
        y.peak_sensor_A=adc.receiver.peak; y.current_fault=drive.stop;
        y.angle_shift=encoder.current_error;
        y.sent_A=sent;
        y.extra_A=c.track_hz ? sent-clamp(amps,-c.cap,c.cap) : 0.;
        y.used_angle=used; y.fit_rate=align.speed; y.angle_fault=align.fault;
        y.adjustment=addition; y.repeat_error=repeat.amplitude;
        y.repeat_phase=repeat.lead; y.repeat_block=repeat.blocked;
        y.request=u.target; y.estimated=control.est; y.sensed=sensed;
        y.apparent_accel=apparent/steps; y.guide=guide/steps;
        y.dead_load=dead_load/steps; y.counter_delta=w.opposed*change;
        y.calibrated=calibrated;
        y.acc_foot=distal.value; y.acc_number=distal.out;
        y.height=w.face_mass ? rim.point() : p.joint.y;
        y.tilt=rim.displacement/w.rim_inner;
        y.tilt_rate=rim.rate/w.rim_inner;
        y.moment=rim.moment/steps;
        y.rim_bound=rim.excursion;
        y.post_peak=rim.peak;
        y.lace_peak=rim.thrust; y.lace_travel=rim.strain; y.lace_count=rim.attached;
        y.under=w.under_mass ? p.joint.under.z : p.joint.foot;
        y.under_speed=w.under_mass ? p.joint.under.speed : p.joint.heel;
        y.acc_clip=distal.clip;
        y.acc_rail=distal.rail; y.acc_ready=distal.ready;
        y.acc_peak=distal.peak; y.recovered=distal.recovered;
        y.compensate=distal.correction;
        y.sensitivity_N=influence/steps;
        y.side_adjust=adjust;
        y.lateral_work=section.work;
        y.free_stroke=section.free;
        y.reaction_k=section.k;
        y.memory_N=pad.material.turn; y.creep_N=pad.material.creep;
        y.thermal_N=pad.material.thermal; y.shape_N=pad.material.shape;
        y.acceleration=control.support.accel; y.carry=control.support.force;
        y.sag_m=control.support.offset; y.bridge=bridge/steps; y.corrected=corrected;
        y.surface_work=surface_work;
        y.actual=mean/steps; y.peak=peak;
        y.least=minimum; y.free_fraction=free_fraction/steps;
        y.carrier=p.joint.y; y.carrier_speed=p.joint.u;
        y.foot=w.beam_k ? p.joint.foot : p.joint.y;
        y.face_mean=face_mean/steps;
        y.foot_speed=w.beam_k ? p.joint.heel : p.joint.u;
        y.beam_force=through/steps;
        y.foot_load=premass/steps;
        y.beam_loss=p.joint.beam_loss;
        y.inward=layer/steps; y.layer_J=p.joint.face.dissipated;
        y.finger=w.face_mass ? p.joint.face.z : y.carrier;
        y.speed=w.face_mass ? p.joint.face.speed : y.carrier_speed;
        y.joint=joint/steps;
        y.resistance=dry/steps; y.drag_J=p.joint.dissipated; y.stuck=stopped_time/steps;
        y.x=p.x; y.v=p.v; y.theta=p.angle(); y.encoder=angle;
        y.indicated=control.orientation; y.magnet=p.magnetic;
        y.trim=control.trim; y.amps=amps; y.q=charge/steps;
        y.extra_speed=control.extra_speed;
        y.derived=control.inferred_speed; y.portion=control.gain;
        y.follow=control.follow; y.yielding=control.yielding;
        y.planned=control.travel.speed; y.scale=control.travel.scale; y.probe=control.travel.span_x;
        y.q_adc=drive.q; y.d_adc=drive.d;
        y.pu=drive.pwm[0]; y.pv=drive.pwm[1]; y.pw=drive.pwm[2];
        y.max_amp=p.largest; y.heat=p.heat; y.source=p.dc; y.work=p.work;
        if(voice.type) {
            y.fine_ok=fine.ready && !stopped;
            y.fine_scale=fine.scale;
            y.fine_base=fine.zero;
            y.fine_block=fine.blocked;
            y.fine_full=fine.full;
            y.fine_stroke=fine.travel;
            y.aux_volts=aux;
            y.aux_x=voice.x;
            y.aux_speed=voice.v;
            y.aux_current=voice.i;
            y.aux_source=voice.input;
            y.aux_heat=voice.heat;
            y.aux_stroke=voice.stroke;
            y.aux_peak=voice.peak;
            y.aux_rod=voice.load;
            y.aux_force=aux_force/steps;
            y.source+=voice.input;
            y.heat+=voice.heat;
        }
        y.energy=p.energy(was_surface)-p.baseline; y.loss=p.loss;
        y.velocity=control.velocity; y.braking=control.braking; y.memory=control.memory;
        y.digital=stopped; y.over=pad.overload; y.witness=pad.samples;
        require(abs(p.x)<5. && abs(p.v)<1000. && p.largest<1000., "divergent state");
        return y;
    }
};

inline void store(const Trace& y,int no,double* dst) {
    require(no==int(sizeof(Trace)/sizeof(double)), "output schema mismatch");
    std::memcpy(dst,&y,sizeof(y));
    for(int k=0;k<no;++k) require(std::isfinite(dst[k]),"nonfinite state");
}
} // namespace touch
