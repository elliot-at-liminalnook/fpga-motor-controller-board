#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>
#include <cstdint>
#include "charge.hpp"

// Balanced three-wire surface PM machine in physical phase coordinates.
// Current sign is bridge to motor. SI units. Phase voltages refer to the
// negative rail except for winding_v, which excludes neutral and path drop.
namespace drive {
using Triple=std::array<double,3>;
constexpr double root3=1.73205080756887729353;
constexpr double tau=6.28318530717958647693;
inline Triple cosines(double c,double s) {
    return {c,-.5*c+.5*root3*s,-.5*c-.5*root3*s};
}
inline Triple quadrature(double c,double s) {
    return {-s,.5*s+.5*root3*c,.5*s-.5*root3*c};
}
inline double dot(const Triple& a,const Triple& b) {
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
}
inline double squared(const Triple& x) { return dot(x,x); }
inline double maxabs(const Triple& a) {
    return std::max({std::abs(a[0]),std::abs(a[1]),std::abs(a[2])});
}
struct Spec {
    double R=.039, L=.000016, Kt=.08;
    double gear=8., efficiency=.9, inertia=.2;
    int poles=7;
    // The physical motor's R excludes switch, local shunt and harness.
    double switch_R=.0067, shunt_R=.0005, wire_R=0.;
    double diode_V=.8, diode_R=.0067;
    double viscous=0.;
    double pole_C=0.;
    enum Mode { FREE, CLAMP, DYNO } mode=FREE;
    void check() const {
        if (!(R>0 && L>0 && Kt>0 && gear>=1 && efficiency>0 && efficiency<=1 &&
            inertia>0 && poles>0 && switch_R>=0 && shunt_R>=0 && wire_R>=0 &&
            diode_R>=0 && diode_V>=0 && viscous>=0 && pole_C>=0)) throw std::logic_error("invalid motor data");
    }
};
struct Energy {
    double dc=0, charge=0, bridge=0, winding=0, shunt=0, wire=0, diode=0;
    double shaft=0, gear=0, damping=0, external=0, floating=0;
    double electric_losses() const {return charge+bridge+winding+shunt+wire+diode;}
    double copper() const {return winding+wire+shunt;}
    double total_losses() const {return electric_losses()+gear+damping;}
};
struct Mechanical {
    double q=0, w=0; // joint position, joint speed
};
struct Motor {
    Spec p;
    Mechanical joint{};
    ChargeNetwork caps{};
    Triple i{}, winding_v{}, terminal{}, emf{};
    Energy e{};
    double dc_A=0, id=0, iq=0, shaft_Nm=0, output_Nm=0, kcl=0;
    unsigned steps=0, floating_steps=0;
    double theta() const {return p.gear*joint.q;}
    double omega() const {return p.gear*joint.w;}
    double field() const {return .5*p.L*squared(i)+caps.field(p.pole_C);}
    double kinetic() const {return .5*p.inertia*joint.w*joint.w;}
    double balance(double initial=0) const {
        return initial+e.dc-e.total_losses()-e.external-e.floating-field()-kinetic();
    }

    // Three diagonal branches plus an isolated neutral. Each off phase has
    // three regions. Either diode can conduct, or the phase ends with zero
    // current and its voltage lies between clamps. Solve for zero sum of
    // currents with a monotone piecewise-linear residual.
    struct Leg {
        double d, z, bottom, top;
        bool off;
        double out(double neutral) const {
            double x=neutral-d;
            return (std::clamp(x,bottom,top)-x)/z;
        }
    };
    static double star(const Leg (&l)[3]) {
        double min=1e100,max=-1e100;
        for(const auto& k:l) {
            min=std::min(min,k.d+k.bottom);
            max=std::max(max,k.d+k.top);
        }
        // Search affine regions directly. With three legs there are
        // at most six breakpoints. Fall back to bisection at ties.
        double x=.5*(min+max);
        for(int loop=0;loop<6;loop++) {
            double slope=0,sum=0;
            for(const auto& k:l) {
                if (!k.off || x<k.d+k.bottom || x>k.d+k.top) {
                    double cut=x<k.d+k.bottom?k.bottom:k.top;
                    slope+=1./k.z;
                    sum+=(k.d+cut-x)/k.z;
                }
            }
            if (slope==0. || std::abs(sum)<1e-13) return x;
            if (sum>0) min=x; else max=x;
            double next=x+sum/slope;
            if (next==x) return x;
            x=(next>=min && next<=max)?next:.5*(min+max);
        }
        for(int loop=0;loop<56;loop++) {
            x=.5*(min+max);
            double f=l[0].out(x)+l[1].out(x)+l[2].out(x);
            if (std::abs(f)<1e-13) break;
            if (f>0.) min=x; else max=x;
        }
        return x;
    }
    Triple charge_step(unsigned gates,double volts,double dt) {
        double react=2*p.L/dt;
        double path=p.R+p.wire_R+p.shunt_R;
        ChargeLeg l[3];
        ChargeLeg::Point point[3];
        dc_A=0.;
        for(int k=0;k<3;k++) {
            int state=(gates&(1<<k))?-1:((gates&(8<<k))?1:0);
            if(!state) {
                // The lumped rail can change between calls. An open pole
                // above the new upper diode clamp returns its excess charge
                // before the free-ramp solve. Account for the diode drop and
                // voltage mismatch independently, even if it then floats.
                double v=std::clamp(caps.v[k],-p.diode_V,volts+p.diode_V);
                double delta=caps.v[k]-v;
                if(delta!=0.) {
                    double q=p.pole_C*delta;
                    if(delta>0.) dc_A-=q/dt;
                    e.diode+=p.diode_V*std::abs(q);
                    e.charge+=.5*delta*q;
                    caps.v[k]=v;
                }
            }
            l[k]={react*i[k]-emf[k],react+path+(state?p.switch_R:0.),caps.v[k],
                  volts,p.diode_V,p.pole_C/dt,state};
        }
        double center=caps.solve(l,point);
        Triple mid;
        double residual=0.;
        for(int k=0;k<3;k++) {
            const auto& b=point[k];
            double m=mid[k]=b.M;
            double i2dt=m*m*dt;
            if (b.high) dc_A+=b.rail;
            double extra=l[k].state ? p.switch_R*m : 0.;
            terminal[k]=b.mean-extra;
            winding_v[k]=terminal[k]-center-(path-p.R)*m;
            if (l[k].state) {
                double delta=b.end-caps.v[k];
                e.charge+=.5*p.pole_C*delta*delta;
                e.bridge+=p.switch_R*i2dt;
            } else {
                e.diode+=p.diode_V*std::abs(b.rail)*dt;
                if (!b.rail) ++floating_steps;
            }
            e.winding+=p.R*i2dt;
            e.shunt+=p.shunt_R*i2dt;
            e.wire+=p.wire_R*i2dt;
            caps.v[k]=b.end;
            i[k]=2*m-i[k];
            residual+=i[k];
        }
        kcl=std::max(kcl,std::abs(residual));
        if (std::abs(residual)>1.e-7 || !std::isfinite(dc_A))
            throw std::logic_error("unbalanced winding currents");
        // Remove only the checked roundoff term of the isolated star.
        for(auto& x:i) x-=residual/3.;
        return mid;
    }

    // gates: low U/V/W in bits 0/1/2, high in 3/4/5.
    void step(unsigned gates,double volts,double load_Nm,double dt) {
        if (gates>63 || (gates&(gates>>3)) || !(volts>0) || !(dt>0))
            throw std::domain_error("invalid state or overlapping switches");
        ++steps;
        double w=joint.w;
        double a=p.poles*p.gear*(joint.q+.5*dt*w);
        double c=std::cos(a),s=std::sin(a);
        auto d=cosines(c,s),q=quadrature(c,s);
        double bemf=(2./3.)*p.Kt*p.gear*w;
        double path_R=p.R+p.shunt_R+p.wire_R;
        double react=p.L/dt;
        bool all=true;
        Triple midpoint;
        for(int k=0;k<3;k++) emf[k]=bemf*q[k];
        if (p.pole_C>0.) midpoint=charge_step(gates,volts,dt);
        else {
            Leg l[3];
            double center=0.;
            for(int k=0;k<3;k++) {
                bool hi=gates&(8<<k);
                bool off=!hi && !(gates&(1<<k));
                all=all&&!off;
                double r=path_R+(off?p.diode_R:p.switch_R);
                double rail=hi?volts:0;
                l[k]={(react-r*.5)*i[k]-emf[k],react+r*.5,
                      off?-p.diode_V:rail,off?volts+p.diode_V:rail,off};
                center+=(l[k].d+rail);
            }
            center=all ? center/3. : star(l);
            dc_A=0;
            double residual=0.;
            for(int k=0;k<3;k++) {
                double old=i[k];
                const Leg& b=l[k];
                double next=b.out(center);
                if (std::abs(next)<1e-13) next=0;
                bool floating=b.off && next==0;
                double im=midpoint[k]=.5*(next+old);
                i[k]=next;
                residual+=next;
                double i2dt=im*im*dt;
                double u=emf[k]+p.R*im+react*(next-old);
                winding_v[k]=u;
                terminal[k]=center+u+(p.shunt_R+p.wire_R)*im;
                if (floating) {
                    // Last fractional step to zero. Record the entire ambiguous
                    // source work independently instead of counting it as heat.
                    ++floating_steps;
                    e.floating-=terminal[k]*im*dt;
                } else if (b.off) {
                    if (next<0) dc_A+=im;
                    e.diode+=p.diode_R*i2dt+p.diode_V*std::abs(im)*dt;
                } else {
                    if (gates&(8<<k)) dc_A+=im;
                    e.bridge+=p.switch_R*i2dt;
                }
                e.winding+=p.R*i2dt;
                e.shunt+=p.shunt_R*i2dt;
                e.wire+=p.wire_R*i2dt;
            }
            kcl=std::max(kcl,std::abs(residual));
            if (std::abs(residual)>1e-7 || !std::isfinite(dc_A))
                throw std::logic_error("star current does not balance");
        }
        e.dc+=volts*dc_A*dt;
        id=(2./3.)*dot(midpoint,d); iq=(2./3.)*dot(midpoint,q);
        shaft_Nm=p.Kt*iq;
        double ideal=p.gear*shaft_Nm;
        output_Nm=ideal*(ideal*w>=0 ? p.efficiency : 1./p.efficiency);
        double friction=p.viscous*w;
        if (p.mode==Spec::FREE)
            joint.w+=(output_Nm-load_Nm-friction)*dt/p.inertia;
        else load_Nm=output_Nm-friction; // dynamometer reacts against drive
        double distance=.5*(w+joint.w)*dt;
        joint.q+=distance;
        e.shaft+=ideal*w*dt;
        e.gear+=(ideal-output_Nm)*distance;
        e.damping+=friction*distance;
        e.external+=load_Nm*distance;
    }
};
} // namespace drive
