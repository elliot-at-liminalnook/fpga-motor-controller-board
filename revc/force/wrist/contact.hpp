#pragma once
#include "serial_arm.hpp"
#include <cmath>
#include <stdexcept>
#include <algorithm>
#include <istream>
#include <ostream>

// An ideal vertical guide at the two-link tip. The moving surface is
// part of the carried payload already in the rigid mass inventory.
// Horizontal velocity stays tied to the wrist. Its vertical momentum
// and any contact load act through the guide spring and damper.
namespace cushion {
using limb::Matrix;
using limb::Pair;
struct Guide {
    double mass=0.,k=0.,drag=0.,stroke=0.,stop_k=0.,stop_c=0.;
    double plateau=0.,max_drag=0.,wall_drag=18.,length=0.;
    int sensing=0;
    double z=0.,v=0.,heat=0.,collision=0.,hard_loss=0.;
    double high=0.,low=0.,link_high=0.,speed_high=0.,end_high=0.;
    double link=0.,direct=0.,bottom=0.;
    void load(std::istream& in) {
        if(!(in>>mass>>k>>drag>>stroke>>stop_k>>stop_c>>plateau>>max_drag>>sensing>>wall_drag>>length)
           || !(sensing>=0 && sensing<=1 && mass>=0. && mass<=.5 &&
              k>0. && drag>=0. && stroke>0. && stop_k>0. && stop_c>=0.
              && plateau>=0. && max_drag>=0. && wall_drag>=0. && length>=0.))
            throw std::invalid_argument("moving surface parameters");
    }
    void begin() {
        low=high=link_high=speed_high=end_high=direct=link=bottom=0.;
    }
    static double clip(double x,double limit) {
        return limit>0.?std::clamp(x,-limit,limit):x;
    }
    double over(double x) const {return x-std::clamp(x,-stroke,stroke);}
    double viscous(double depth,double speed) const {
        if(depth<=0.)return 0.;
        return wall_drag*std::max(speed,0.)*(length>0.?std::min(1.,depth/length):1.);
    }
    double stored(double x) const {
        double r=clip(k*x,plateau)/k;
        double stop=over(x);
        return k*r*(x-.5*r)+.5*stop_k*stop*stop;
    }
    double spring(double x,double u) const {
        double stop=over(x);
        return clip(k*x,plateau)+stop_k*stop+clip(drag*u,max_drag)
                +(stop*u>0.?stop_c*u:0.);
    }
    template<class Arm>
    double contact(const Arm& a) const {
        double p=z-a.barrier;
        return p>0.?a.contact*p+viscous(p,v):0.;
    }
    template<class Arm>
    static double velocity(const Arm& a) {
        return a.body.vertical(std::cos(a.q.h),std::cos(a.q.h+a.q.e)).dot(a.w);
    }
    template<class Arm>
    double indicate(const Arm& a) const {
        if(sensing==0)return contact(a);
        return spring(a.body.height(a.q)-z,velocity(a)-v);
    }
    template<class Arm>
    double adjustment(const Arm& a) const {
        if(!mass)return 0.;
        double h=a.body.height(a.q),w=velocity(a);
        // Gravity preload m*g cancels the change in potential m*g*(z-h).
        double old=std::max(h-a.barrier,0.);
        double now=std::max(z-a.barrier,0.);
        return .5*mass*(v*v-w*w)+stored(h-z)+.5*a.contact*(now*now-old*old);
    }
    template<class Arm>
    void move(Arm& a,Matrix& m,Pair& pull,double ch,double cs,double h) {
        auto jac=a.body.vertical(ch,cs);
        auto speed=jac.dot(a.w);
        double abs_w=a.w.h+a.w.e;
        double jdot=-a.body.l1*std::sin(a.q.h)*a.w.h*a.w.h
                    -a.body.l2*std::sin(a.q.h+a.q.e)*abs_w*abs_w;
        // Remove precisely the constrained vertical contribution to the
        // inertia and the centripetal term. The preload preserves gravity.
        m.a-=mass*jac.h*jac.h;
        m.b-=mass*jac.h*jac.e;
        m.d-=mass*jac.e*jac.e;
        double x=a.body.height(a.q)-z;
        double u=speed-v;
        double stop=over(x);
        double guard=stop*u>0.?stop_c*u:0.;
        double resistance=clip(drag*u,max_drag);
        double f=clip(k*x,plateau)+resistance+stop_k*stop+guard;
        double ground=contact(a);
        double skin=viscous(z-a.barrier,v);
        pull=pull+jac*(f-mass*jdot);
        heat+=resistance*u*h;
        hard_loss+=guard*u*h;
        collision+=skin*v*h;
        a.contact_loss+=((resistance+guard)*u+skin*v)*h;
        a.peak_force=std::max(a.peak_force,ground);
        a.peak_penetration=std::max(a.peak_penetration,z-a.barrier);
        high=std::max(high,x);
        low=std::min(low,x);
        link_high=std::max(link_high,std::abs(f));
        speed_high=std::max(speed_high,std::abs(v));
        end_high=std::max(end_high,std::abs(stop));
        bottom+=double(stop!=0.)*h;
        link+=f*h;
        direct+=ground*h;
        z+=v*h;
        v+=(f-ground)*h/mass;
    }
    template<class Arm>
    void emit(std::ostream& out,const Arm& a,int j) const {
        double h=a.body.height(a.q),w=velocity(a);
        out<<j<<" "<<h<<" "<<w<<" "<<z<<" "<<v<<" "<<high<<" "<<low<<" "<<end_high
           <<" "<<link_high<<" "<<speed_high<<" "<<bottom<<" "<<link<<" "<<direct
           <<" "<<heat<<" "<<collision<<" "<<hard_loss<<" "<<stored(h-z)
           <<" "<<adjustment(a)<<" "<<a.peak_force<<" "<<a.mismatch()<<"\n";
    }
};
} // namespace cushion
