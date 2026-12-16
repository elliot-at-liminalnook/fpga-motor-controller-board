#pragma once
#include "shear.hpp"

namespace touch {
#define FIELD(name, default_value) double name;
struct Object {
#include "object.def"
};
struct Motion {
#include "motion.def"
};
struct Capture {
#include "object_trace.def"
};
#undef FIELD

// With local horizontal closing displacement X and vertical relative
// displacement Z, indentation is c*X+s*Z. Sliding is c*Z-s*X.
// N and Q are the associated contact forces, both in the tilted frame.
struct Plane {
    const double s,c;
    explicit Plane(double angle):s(std::sin(angle)),c(std::cos(angle)) {
        require(abs(angle)<=.27,"angle outside study");
    }
    void apply(World& w) const {
        if(!s) return;
        require(w.face_mass && w.power==1. && !(w.g1 || w.g2 || w.g3) &&
                !w.contact_law && !w.skin && !w.dissipation,"inclination needs a linear contact");
        // Normal reaction projected onto horizontal is K*c²*(X+s/c*Z).
        w.pad/=c*c;
    }
    void normal(Trace& y) const {
        y.actual/=c; y.peak/=c; y.least/=c;
    }
};

// A translating block with the indicated mass. A frictionless guide
// prevents rotation. The arm moves vertically, and both contact surfaces
// move up together. Each pad's normal loading is solved by its own axis.
class Block {
public:
    const Plane left_face,right_face;
    const bool tilted;
private:
    const Object& o;
    Skin a,b;
    double m,h,v,y,lift=0.;
    double u,x,stored0;
    Response sa,sb;
    Capture q{};

    double energy() const {
        return .5*m*v*v+m*o.weight*y+sa.energy+sb.energy;
    }
    void vertical(const Motion& z,double step,double drop_a,double drop_b,
                  double x_a,double x_b) {
        auto& L=left_face;
        auto& R=right_face;
        double up_a=0.,up_b=0.;
        const double weight=o.weight*m+z.down;
        double guess=step-h*v;
        double travel=0., next_v=0.;
        // Implicit midpoint: solve the relative displacement consistent
        // with both pad impulses and the unilateral support. The final
        // fallback bisects a bracket constructed from the friction cones.
        double lo=0.,hi=0.;
        int it=0;
        for(;;++it) {
            require(it<72,"vertical convergence");
            sa=a.predict(L.c*(guess-drop_a)-L.s*x_a,q.ona,z.mu_a,h);
            sb=b.predict(R.c*(guess-drop_b)-R.s*x_b,q.onb,z.mu_b,h);
            up_a=L.s*q.ona+L.c*sa.force;
            up_b=R.s*q.onb+R.c*sb.force;
            next_v=v+h*(up_a+up_b-weight)/m;
            travel=.5*h*(next_v+v);
            double back=step-max(-y,travel);
            if(abs(back-guess)<2.e-15) break;
            if(it<10) { guess=back; continue; }
            if(it==10) {
                double center=step-h*v+.5*h*h*weight/m;
                double span=.5*h*h*(4.*(q.ona*z.mu_a+q.onb*z.mu_b)+abs(L.s)*q.ona+abs(R.s)*q.onb+1.)/m;
                lo=min(step+y,center-span)-1.e-12;
                hi=max(step+y,center+span)+1.e-12;
            } else if(guess>back) hi=guess;
            else lo=guess;
            guess=.5*(lo+hi);
        }
        q.iterations=max(q.iterations,double(it+1));
        double up=up_a+up_b;
        if(y+travel<0.) {
            // A fully inelastic landing removes the energy left when the
            // object hits its rest. At rest a support can push only up.
            travel=-y;
            double removed=.5*m*v*v+(up-weight)*travel;
            require(removed>=-1.e-10,"floor gain");
            q.ground_J+=removed;
            q.floor+=(m*(0.-v)/h+weight-up)/o.refine;
            y=0.; v=0.;
        } else {
            v=next_v;
            y+=travel;
        }
        a.commit();
        b.commit();
        q.shear_a+=up_a/o.refine;
        q.shear_b+=up_b/o.refine;
        q.tangential_a+=sa.force/o.refine;
        q.tangential_b+=sb.force/o.refine;
        q.rotation_J+=L.s*(q.ona*(step-drop_a-travel)+sa.force*x_a)
                     +R.s*(q.onb*(step-drop_b-travel)+sb.force*x_b);
        q.normal_a+=sa.small_normal/o.refine;
        q.normal_b+=sb.small_normal/o.refine;
        q.strip_a+=sa.small_shear/o.refine;
        q.strip_b+=sb.small_shear/o.refine;
        q.slip_a+=sa.slipped;
        q.slip_b+=sb.slipped;
        q.partial_a+=sa.early;
        q.partial_b+=sb.early;
        q.heat_J+=sa.heat+sb.heat;
        q.arm_J+=up*step;
        q.bend_J+=up_a*drop_a+up_b*drop_b;
        q.disturbance_J-=z.down*travel;
        q.vertical_J=energy()-stored0;
        q.balance_J=q.arm_J+q.disturbance_J-q.heat_J-q.ground_J-q.vertical_J-q.bend_J-q.rotation_J;
    }

public:
    Block(const Object& obj,const Shear& left,const Shear& right)
      : left_face(obj.tilt_a), right_face(obj.tilt_b), tilted(obj.tilt_a || obj.tilt_b),
        o(obj), a(left), b(right), m(o.mass), h(dt/o.refine),
        v(o.velocity), y(o.height), u(o.lateral), x(o.center) {
        require(m>=.0005 && m<=100. && y>=0. && o.weight>=0. && o.viscous>=0.
              && whole(o.translation,0.,1.) && whole(o.isolated,0.,1.)
              && whole(o.refine,1.,64.) && (o.translation || !o.lateral)
              && !(o.isolated && o.translation),"object settings");
        require(!tilted || o.translation,"inclined object must translate");
        stored0=energy();
    }
    double midpoint() const { return x+.5*dt*u; }
    double relative(const Motion& z) const {
        return .5*(z.lift+lift)-y-.5*dt*v+o.height;
    }
    double side_speed() const { return u; }
    Capture move(const Motion& z,double left,double right,double exchanged,
                 double drop_a=0.,double drop_b=0.,double x_a=0.,double x_b=0.) {
        require(abs(z.lift)<100. && abs(z.side)<10000. && abs(z.down)<10000.
              && z.load_a>=0. && z.load_b>=0. && (o.translation || !z.side)
              && (o.isolated || !(z.load_a || z.load_b)), "object motion");
        q.ona=o.isolated ? z.load_a : left;
        q.onb=o.isolated ? z.load_b : right;
        q.tangential_a=q.tangential_b=0.;
        q.floor=q.shear_a=q.shear_b=q.iterations=0.;
        q.normal_a=q.normal_b=q.strip_a=q.strip_b=0.;
        double step=(z.lift-lift)/o.refine;
        for(int j=0;j<int(o.refine);++j) vertical(z,step,drop_a/o.refine,
            drop_b/o.refine,x_a/o.refine,x_b/o.refine);
        q.horizontal_a=left_face.c*q.ona-left_face.s*q.tangential_a;
        q.horizontal_b=right_face.c*q.onb-right_face.s*q.tangential_b;
        if(o.translation) {
            double speed=(m*u+.5*dt*(q.horizontal_a-q.horizontal_b+z.side))/(m+.5*dt*o.viscous);
            double inc=dt*speed;
            q.side_loss_J+=inc*o.viscous*speed;
            q.side_work_J+=inc*z.side;
            x+=inc;
            u=2.*speed-u;
            q.motion_J=.5*m*(sq(u)-sq(o.lateral));
            q.cross_J=exchanged+q.side_work_J-q.side_loss_J-q.motion_J+q.rotation_J;
        }
        lift=z.lift;
        q.center=x; q.lateral=u;
        q.height=y; q.speed=v; q.lift=lift; q.relative=lift-y+o.height;
        q.bulk_a=sa.last; q.bulk_b=sb.last;
        q.delta_a=sa.last-sa.first;
        q.delta_b=sb.last-sb.first;
        return q;
    }
};

} // namespace touch
