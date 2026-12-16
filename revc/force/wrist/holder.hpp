#pragma once
#include "serial_arm.hpp"
#include "../force/wrist/stylus.hpp"

// Couple the pressure stand into the arm in place of its fixed vertical
// payload. The axis has an independent current loop, not an ideal force
// source. All three moving bodies react back onto the links and drives.
namespace cushion {
struct Guide {
    stylus::Tool tool{};
    double mass=0.;
    int n=0;
    std::array<stylus::Action,8000> path{};
    void load(std::istream& in) {
        tool.configure(in);
        mass=tool.total();
        if(!(in>>n) || n<1 || n>8000)throw std::invalid_argument("tool frames");
        for(int k=0;k<n;k++) {
            auto& c=path[k];
            if(!(in>>c.target>>c.fault) || !(c.target>=-1. && c.target<50. &&
                c.fault>=0 && c.fault<=8))throw std::invalid_argument("tool reading");
        }
    }
    template<class Arm>
    void begin(int j,Arm& a) {
        if(j>=n || std::abs(tool.p.level-a.barrier)>1.e-14 ||
            std::abs(tool.p.wall-a.contact)>1.e-9)
            throw std::logic_error("inconsistent arm states");
        tool.start(j,a.body.height(a.q),a.barrier,path[j],a.cut<0 || j<a.cut);
        // A local denial removes the remaining two bridges two frames later.
        if(tool.guard.denied==j && (a.cut<0 || a.cut>j+2)) {
            a.cut=j+2;a.cutoff=stylus::frame*a.cut;
        }
    }
    // Same delivered gauge value for arm and tool. No hidden wall
    // reaction, penetration or velocity goes into either controller.
    template<class Arm>double indicate(const Arm&)const{return tool.pressure.output;}
    double viscous(double,double)const{
        throw std::logic_error("rigid guide queried by stylus fixture");
    }
    template<class Arm>static double velocity(const Arm& a) {
        return a.body.vertical(std::cos(a.q.h),std::cos(a.q.h+a.q.e)).dot(a.w);
    }
    template<class Arm>
    double adjustment(const Arm& a)const {
        double h=a.body.height(a.q);
        return tool.physical(h,a.barrier)+.5*tool.p.inductance*stylus::square(tool.amps)-
            .5*(mass*stylus::square(velocity(a))+a.contact*stylus::square(std::max(0.,h-a.barrier)));
    }
    double losses()const{return tool.loss+tool.hitting+tool.rub+tool.copper;}
    template<class Arm>
    void move(Arm& a,limb::Matrix& m,limb::Pair& pull,double ch,double cs,double dt) {
        auto jac=a.body.vertical(ch,cs);
        double h=a.body.height(a.q);
        double jdot=-a.body.l1*std::sin(a.q.h)*stylus::square(a.w.h)-
                   a.body.l2*std::sin(a.q.h+a.q.e)*stylus::square(a.w.h+a.w.e);
        m.a-=mass*jac.h*jac.h;m.b-=mass*jac.h*jac.e;m.d-=mass*jac.e*jac.e;
        double before=losses(),supply=tool.input;
        a.peak_penetration=std::max(a.peak_penetration,tool.z-a.barrier);
        double f=tool.advance(h,jac.dot(a.w),a.barrier,0.,dt);
        pull=pull+jac*(f-mass*jdot);
        a.contact_loss+=losses()-before;
        a.energy+=tool.input-supply;
        a.peak_force=tool.out.peak;
    }
    template<class Arm>
    void emit(std::ostream& out,const Arm& a,int j) {
        if(j!=tool.out.j)throw std::logic_error("wrong tool frame");
        tool.finish(a.body.height(a.q),velocity(a),a.barrier);
        tool.out.write(out);
    }
};
} // namespace cushion
