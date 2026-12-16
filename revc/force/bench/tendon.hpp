#pragma once
#include "base.hpp"
#include "rim.hpp"
#include "voice.hpp"
#include "cross.hpp"

namespace touch {
// Rigid dry friction. Over a short interval with fixed applied force,
// integrate both sides of a reversal, including a possible stop. The
// returned average speed, final speed and dissipated work are distinct.
struct Travel {
    double mean, end, dry, power, stationary;
};
inline Travel slide(const World& w, double v, double h_over_m, double f, double limit,
                    bool& released) {
    if(!limit) return {v+.5*h_over_m*f,v+h_over_m*f,0.,0.,double(!v && !f)};
    // The instantaneous drop at breakaway has two possible solutions
    // inside the static interval. After crossing the static limit do
    // not re-enter stick just because motion reduced viscous effort in
    // a later iteration of this same substep.
    double threshold=limit*((released && !w.stribeck) ? w.sliding : 1.);
    if(!v && abs(f)<=threshold) return {0.,0.,f,0.,1.};
    if(!v) released=true;
    double fraction=w.sliding;
    if(w.stribeck) fraction+=(1.-fraction)*std::exp(-sq(v/w.stribeck));
    double rubbing=std::copysign(fraction*limit,v ? v : f);
    double end=v+h_over_m*(f-rubbing);
    if(!v || v*end>=0.) {
        double mean=.5*(v+end);
        return {mean,end,rubbing,rubbing*mean,0.};
    }
    double stop=v/(v-end);
    double before=.5*v*stop;
    if(abs(f)<=threshold)
        return {before,0.,stop*rubbing+(1.-stop)*f,before*rubbing,1.-stop};
    released=true;
    double opposite=std::copysign((w.stribeck ? 1. : w.sliding)*limit,f);
    end=h_over_m*(1.-stop)*(f-opposite);
    double after=.5*end*(1.-stop);
    return {before+after,end,stop*rubbing+(1.-stop)*opposite,
            before*rubbing+after*opposite,0.};
}

// Four elastic sliders retain direction and turning points. Relative
// yield distances and load shares follow the shape in Boegli et al.,
// ACC 2012 Table I. This is a passive Maxwell slip alternative. It has
// neither their sliding relaxation law nor a fit to a finger bearing.
struct MicroSlip {
    std::array<double,4> k{}, f{}, limit{}, next{};
    double stored=0., loss=0.;
    explicit MicroSlip(const World& w) {
        constexpr double weights[]={.067,.056,.047,.83};
        constexpr double slopes[]={12.,2.5,.71,.79};
        if(w.pre) for(int j=0;j<4;++j) {
            limit[j]=weights[j]*(1.-w.hard_share);
            k[j]=(1.-w.hard_share)*w.dry/w.pre*weights[3]*slopes[j]/slopes[3];
        }
    }
    double predict(double dx, double normal) {
        double total=0.;
        loss=0.;
        for(int j=0;j<4;++j) {
            double cap=limit[j]*normal;
            double start=clamp(f[j],-cap,cap);
            // Falling normal force can only remove stored energy.
            if(start!=f[j]) loss+=.5*(sq(f[j])-sq(start))/k[j];
            double trial=start+k[j]*dx;
            double end=clamp(trial,-cap,cap);
            next[j]=end;
            double elastic=1.;
            if(end!=trial && dx) {
                elastic=clamp((end-start)/(k[j]*dx),0.,1.);
                loss+=cap*abs(dx)*(1.-elastic);
            }
            total+=.5*(start+end)*elastic+end*(1.-elastic);
        }
        return total;
    }
    void commit() {
        stored=0.;
        for(int j=0;j<4;++j) {
            f[j]=next[j];
            stored+=.5*sq(f[j])/k[j];
        }
    }
};

struct Joint {
    const World& w;
    const bool split, active;
    const double h, hm, hd, half;
    MicroSlip micro;
    Voice voice;
    Face face;
    Rim rim;
    static World guide_layer(World v) {
        v.face_mass=v.under_mass;
        v.face_spring=v.under_spring;
        v.face_knee=v.under_knee;
        v.face_stiff=v.under_stiff;
        v.face_dash=v.under_dash;
        v.face_visc=v.under_visc;
        v.face_span=v.face_web=v.face_grade=v.face_curve=v.face_ramp=0.;
        return v;
    }
    const World layer;
    Face under;
    double on_under=0.;
    // A finite stiffness resolves a second mass behind the light
    // surface. If absent, that mass moves with the carrier as before.
    const bool flexible;
    Section section;
    double foot, heel, foot_load=0., beam_force=0., strain=0., beam_loss=0.;
    double on_face=0., guide=0.,shear_x=0.,surface_rate=0.;
    double y, u, acceleration=0., transfer=0., friction=0., dissipated=0., stick=0.;
    Joint(const World& world, double step, double total)
      : w(world), split(w.series>0.),
        active(split || w.dry || w.per_load || w.output_dry), h(step),
        hm(h/(split ? w.inertia*sq(w.ratio/w.radius) : total)),
        hd(split ? h/(w.load_mass-(w.beam_k ? w.tip_mass : 0.)) : 0.), half(.5*w.gap), micro(w),
        voice(w,h),face(w,h),rim(w,face),layer(guide_layer(w)),under(layer,h),flexible(w.beam_k>0.),section(w),
        foot(w.x0-w.extension), heel(w.v0-w.relative),
        y(w.x0-w.extension), u(w.v0-w.relative) {}

    // Signed distance outside the slack interval, continuous at the edges.
    static double outside(double x,double width) {
        return x-clamp(x,-width,width);
    }
    double energy(double motor) const {
        if(!split) return micro.stored;
        double offset=outside(motor-y,half);
        double base=w.under_mass ? under.z : flexible ? foot : y;
        double distal=w.rim ? rim.energy(base-face.z) : w.face_mass ? face.energy(base) : 0.;
        if(w.under_mass) distal+=under.energy(foot);
        double kinetic=w.load_mass*sq(u);
        if(flexible) {
            kinetic=(w.load_mass-w.tip_mass)*sq(u)+w.tip_mass*sq(heel);
            distal+=section.energy(y-foot)+w.common_mass*heel*(w.under_mass ? under.speed : face.speed);
        }
        if(voice.type) distal+=voice.energy();
        return distal+micro.stored+.5*(kinetic+w.guide_k*sq(y)+w.series*sq(offset)
                   +w.progressive*sq(outside(offset,w.knee))
                   +w.curve/3.*abs(offset)*sq(offset));
    }

    // The discrete gradient of a tension-only quadratic spring equals
    // its average force along a straight step, including a gap crossing.
    static double average(double a,double b,double slope) {
        return .5*(a+b)*slope;
    }
    double force(double offset,double rate,double& viscous) const {
        double a=outside(offset,half), b=outside(offset+h*rate,half);
        double duty=1.;
        if(half) {
            if(!a && !b) return viscous=0.;
            if(a*b<=0. && rate) duty=clamp((b-a)/(h*rate),0.,1.);
        }
        double spring=w.series*average(a,b,duty);
        if(w.curve) {
            // F = curve * x |x| / 2. Integrate over a full step,
            // including direction changes, without subtracting cubes.
            double sign=a*b<0. ? (abs(b)-abs(a))/(b-a) : std::copysign(1.,a+b);
            spring+=w.curve/6.*sign*duty*(sq(a)+abs(a*b)+sq(b));
        }
        if(w.progressive) {
            double c=outside(offset,half+w.knee), d=outside(offset+h*rate,half+w.knee);
            double ratio=(c*d<=0. && rate) ? clamp((d-c)/(h*rate),0.,1.) : 1.;
            spring+=w.progressive*average(c,d,ratio);
        }
        double result=spring+w.transfer*rate*duty;
        if(half && a*b>=0. && result*spring<0.) result=0.;
        viscous=(result-spring)*rate;
        return result;
    }

    // Determine average velocities together, so the spring exerts equal
    // and opposite force, and back EMF uses the same motion as the rotor.
    Travel advance(double x,double v,double motor,double electrical,double external,
                   double elastic,double& actual,double& lost,double& work,Pad& pad,double surface) {
        double a=v, b=u, viscous=0., restoring=0., f=face.speed;
        double d=heel, e=under.speed, angular=rim.rate;
        Travel rotor{}, finger{};
        bool released=false, distal=false;
        if(voice.type) voice.prepare();
        for(int j=0;;++j) {
            require(j<48,"transmission needs shorter integration");
            double g=f, next=d, middle=e, tilt=angular;
            if(voice.type) voice.predict(a,b,d,f);
            const auto& extra=voice.force;
            double reaction;
            if(w.face_mass) {
                double normal=f-rim.lever*angular;
                elastic=face.reaction(pad,rim.point()-surface+.5*h*normal);
                actual=max(0.,elastic*(1.+w.dissipation*(normal-surface_rate)));
                double z=(w.under_mass ? under.z : flexible ? foot : y)-face.z;
                double relative=(w.under_mass ? e : flexible ? d : b)-f;
                reaction=face.transfer=w.rim ? rim.response(z,relative,angular) : face.tension(z,relative);
                if(w.rim) tilt=rim.rate+.5*h/rim.mass*(rim.lever*actual-rim.restoring);
                g=face.speed+.5*h/w.face_mass*(reaction-actual-on_face+extra.cap);
                if(flexible) {
                    double spring=section.k*((y-foot-section.free)+.5*h*(b-d));
                    double dash=w.beam_b*(b-d);
                    beam_force=spring+dash;
                    strain=spring+w.beam_read_b*dash;
                    if(w.under_mass) {
                        const double support=under.transfer=under.tension(foot-under.z,d-e);
                        double det=w.tip_mass*w.under_mass-sq(w.common_mass);
                        double cap=support-reaction-on_under;
                        double hub=beam_force-support-foot_load;
                        next=heel+.5*h*(w.under_mass*hub-w.common_mass*cap)/det;
                        middle=under.speed+.5*h*(w.tip_mass*cap-w.common_mass*hub)/det;
                    } else if(w.common_mass) {
                        // Simultaneous acceleration of a distributed spring.
                        // Its middle moves when either endpoint moves.
                        double det=w.tip_mass*w.face_mass-sq(w.common_mass);
                        double cap=reaction-actual-on_face;
                        double hub=beam_force-reaction-foot_load;
                        next=heel+.5*h*(w.face_mass*hub-w.common_mass*cap)/det;
                        g=face.speed+.5*h*(w.tip_mass*cap-w.common_mass*hub)/det;
                    } else next=heel+.5*h/w.tip_mass*(beam_force-reaction-foot_load+extra.foot);
                    reaction=beam_force;
                }
            } else {
                reaction=actual=max(0.,elastic*(1.+w.dissipation*b));
            }
            transfer=split ? force(x-y,a-b,viscous) : actual+external;
            double bound=w.dry+w.per_load*abs(transfer);
            if(w.pre) {
                restoring=micro.predict(h*a,bound);
                bound*=w.hard_share;
            }
            if(!split) bound+=w.output_dry;
            rotor=slide(w,v,hm,motor-transfer-restoring-(w.viscous+electrical)*a+extra.x,bound,released);
            guide=w.guide_k*(y+.5*h*b)+w.guide_b*b;
            finger=split ? slide(w,u,hd,transfer-reaction-external-guide+extra.y,w.output_dry,distal) : rotor;
            double diff=max(abs(rotor.mean-a),abs(finger.mean-b));
            if(w.face_mass) {
                diff=max(diff,abs(g-f));
                f=g;
                if(w.rim) {diff=max(diff,abs(tilt-angular)); angular=tilt;}
                if(flexible) {diff=max(diff,abs(next-d)); d=next;}
                if(w.under_mass) {diff=max(diff,abs(middle-e)); e=middle;}
            }
            a=rotor.mean;
            b=finger.mean;
            if(diff<2.e-13) break;
        }
        if(voice.type) voice.commit(lost);
        if(w.pre) micro.commit();
        if(split) guide+=finger.dry;
        if(w.guide_b) lost+=w.guide_b*h*sq(b);
        double dry=rotor.power+(split ? finger.power : 0.)+micro.loss/h;
        require(viscous>=-1.e-10 && dry>=-1.e-10,"active transmission");
        friction=restoring+rotor.dry+(split ? finger.dry : 0.);
        dissipated+=h*dry;
        stick=rotor.stationary;
        if(w.face_mass) {
            double check=pad.press(rim.point()-surface+.5*h*(f-rim.lever*angular),lost);
            require(abs(elastic-check)<2.e-9*(1.+abs(check)),"contact iteration");
            double relative=(w.under_mass ? e : flexible ? d : b)-f;
            double energy=w.rim ? h*rim.power : h*w.face_dash*sq(relative);
            if(w.face_visc && !w.rim)
                energy+=h*relative*face.viscous((w.under_mass ? under.z : flexible ? foot : y)-face.z,relative);
            if(w.under_mass) {
                const double loss=h*(w.under_dash*sq(d-e)+(d-e)*under.viscous(foot-under.z,d-e));
                under.dissipated+=loss;
                under.speed=2.*e-under.speed;
                under.z+=h*e;
                work+=on_under*h*e;
                lost+=loss;
            }
            if(flexible) {
                double damping=h*w.beam_b*sq(b-d);
                beam_loss+=damping;
                lost+=damping;
                work+=foot_load*h*d;
                heel=2.*d-heel;
                foot+=h*d;
            }
            face.dissipated+=energy;
            face.speed=2.*f-face.speed;
            face.z+=h*f;
            if(w.rim) rim.commit((w.under_mass ? under.z : foot)-face.z,angular);
            work+=on_face*h*f;
            lost+=energy;
        }
        // Damping depends on indentation rate. Work across the external
        // port uses total contact force and the speed of the object.
        lost+=h*(w.viscous*sq(a)+(actual-elastic)*(w.face_mass ? f-rim.lever*angular-surface_rate : b)+viscous+dry);
        if(surface_rate) work+=h*actual*surface_rate;
        work+=external*h*b;
        acceleration=(finger.end-u)/h;
        y+=h*b;
        u=finger.end;
        return rotor;
    }
};
} // namespace touch
