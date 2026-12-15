#pragma once
#include "friction.hpp"
#include <algorithm>
#include <cmath>
#include <stdexcept>

// Two coplanar, rigid, revolute links. H is the shoulder, E the elbow
// measured relative to H. Both angles are positive upward at full extension.
// The rotors are retained in the mass matrix. No position servo is idealized
// inside this block. There is no passive handoff or compliance here.
namespace limb {
struct Pair {
    double h=0.,e=0.;
    Pair operator+(Pair b) const{return {h+b.h,e+b.e};}
    Pair operator-(Pair b) const{return {h-b.h,e-b.e};}
    Pair operator*(double c) const{return {h*c,e*c};}
    double dot(Pair v) const{return h*v.h+e*v.e;}
};

struct Matrix {
    double a,b,d;
    double det() const{return a*d-b*b;}
    Pair operator*(Pair v) const{return {a*v.h+b*v.e,b*v.h+d*v.e};}
    Pair solve(Pair force) const {
        double z=det();
        if(!(a>0. && d>0. && z>1.e-12))throw std::domain_error("invalid mass matrix");
        return {(d*force.h-b*force.e)/z,(a*force.e-b*force.h)/z};
    }
};

struct Geometry {
    // Mass matrix at full extension and gravity torques at horizontal.
    double hh=0.,he=0.,ee=0.,gh=0.,ge=0.,l1=0.,l2=0.;
    double coupling() const{return ge*l1/9.80665;}
    Matrix mass(double cos_elbow) const {
        double shift=coupling()*(1.-cos_elbow);
        return {hh-2.*shift,he-shift,ee};
    }
    void check() const {
        if(!(gh>ge && ge>0 && l1>0 && l2>0))throw std::domain_error("invalid link geometry");
        // Determinant is concave in cos(elbow). Check both endpoints.
        for(double s:{-1.,1.})mass(s).solve({});
    }
    Pair bias(Pair w,double sin_elbow,double cos_h,double cos_he) const {
        const double m=coupling()*sin_elbow;
        double elbow=ge*cos_he;
        return {(gh-ge)*cos_h+elbow-m*w.e*(2.*w.h+w.e),elbow+m*w.h*w.h};
    }
    double potential(Pair q) const{return (gh-ge)*std::sin(q.h)+ge*std::sin(q.h+q.e);}
    Pair vertical(double cos_h,double cos_he) const {
        return {l1*cos_h+l2*cos_he,l2*cos_he};
    }
    double height(Pair q) const{return l1*std::sin(q.h)+l2*std::sin(q.h+q.e);}
};

struct Resistance {
    double minus,plus;
    static Resistance mesh(double u,double eta) {
        if(!(eta>0. && eta<=1.))throw std::domain_error("gear efficiency");
        return u>=0. ? Resistance{u-u/eta,u-u*eta}:Resistance{u-u*eta,u-u/eta};
    }
    bool possible(double r) const{return r>=minus-1.e-12 && r<=plus+1.e-12;}
    double moving(double v) const{return v>0. ? plus:minus;}
};

struct Step {Pair speed,reaction;};

// Implicit dry friction. Solve for both velocities and resisting impulses
// together. A stationary shaft can support any reaction in its interval.
inline Step stick(Matrix m,Pair p,Resistance x,Resistance y,double dt) {
    if(!(dt>0.))throw std::domain_error("time step");
    const double oh=p.h/dt,oe=p.e/dt;
    if(x.possible(oh) && y.possible(oe))return {{},{oh,oe}};
    for(double f:{x.plus,x.minus}) {
        double s=(p.h-f*dt)/m.a;
        if((f==x.plus ? s>=0.:s<=0.) || x.plus==x.minus) {
            double r=(p.e-m.b*s)/dt;
            if(y.possible(r))return {{s,0.},{f,r}};
        }
    }
    for(double f:{y.plus,y.minus}) {
        double s=(p.e-f*dt)/m.d;
        if((f==y.plus ? s>=0.:s<=0.) || y.plus==y.minus) {
            double r=(p.h-m.b*s)/dt;
            if(x.possible(r))return {{0.,s},{r,f}};
        }
    }
    for(double f:{x.plus,x.minus})for(double r:{y.plus,y.minus}) {
        Pair v=m.solve({p.h-dt*f,p.e-dt*r});
        if(f==x.moving(v.h) && r==y.moving(v.e))return {v,{f,r}};
    }
    throw std::logic_error("inconsistent slip state");
}

struct Mechanism {
    Geometry body;
    Pair q{},w{};
    double barrier=1.,contact=0.,damping=0.;
    double energy=0.,loss=0.,external=0.,contact_loss=0.;
    double peak_force=0.,peak_penetration=0.;
    double stored() const {
        double compression=std::max(0.,body.height(q)-barrier);
        return .5*w.dot(body.mass(std::cos(q.e))*w)+body.potential(q)+.5*contact*compression*compression;
    }
    double mismatch() const{return energy-loss-contact_loss-external-stored();}
    void advance(Pair drive,Pair eta,Pair push,double dt) {
        double ch=std::cos(q.h),ce=std::cos(q.e),se=std::sin(q.e);
        double sum=ch*ce-std::sin(q.h)*se;
        auto m=body.mass(ce);
        auto pull=body.bias(w,se,ch,sum);
        if(contact>0.) {
            double depth=body.height(q)-barrier;
            if(depth>0.) {
                Pair arm=body.vertical(ch,sum);
                double speed=arm.dot(w);
                double viscous=damping*std::max(0.,speed);
                double force=depth*contact+viscous;
                contact_loss+=viscous*speed*dt;
                peak_force=std::max(peak_force,force);
                peak_penetration=std::max(peak_penetration,depth);
                pull=pull+arm*force;
            }
        }
        const Pair impulse=m*w+(drive-pull-push)*dt;
        auto next=stick(m,impulse,Resistance::mesh(drive.h,eta.h),Resistance::mesh(drive.e,eta.e),dt);
        energy+=drive.dot(w)*dt;
        external+=push.dot(w)*dt;
        // Post-step velocity ensures a nonnegative loss at a stuck reversal.
        loss+=next.reaction.dot(next.speed)*dt;
        q=q+w*dt;
        w=next.speed;
    }
};
} // namespace limb
