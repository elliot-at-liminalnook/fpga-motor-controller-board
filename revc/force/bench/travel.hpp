#pragma once
#include "base.hpp"

namespace touch {
// Causal feedforward for a planned grip change. The feedback task
// supplies the encoder estimate, pressure estimate and next request.
// No object parameters or future reference samples reach this code.
struct Planner {
    const Loop& c;
    double prior=0.,speed=0.,support=0.,scale=1.;
    double historic=0.,encoder=0.,match=0.;
    double early=0.,press=0.,span_x=0.;
    bool origin=false,probing=true;
    const double smooth,adapt,span,lag;
    explicit Planner(const Loop& plan): c(plan),smooth(-std::expm1(-tau*dt*c.plan_hz)),
        adapt(-std::expm1(-tau*dt*c.plan_fit)),
        span(-std::expm1(-tau*dt*c.plan_span)),
        lag(dt/(c.plan_lag+dt)) {}

    double graded(double f,double rest) const {
        // Invert a nominal slope and cubic with a rising graded
        // foundation. Physical motion uses a different stretch law.
        // Both isolated estimates give upper bounds. The total
        // reaction is increasing and convex in compression.
        double r=c.plan_ramp, k=c.plan_support;
        bool graded=c.plan_grade==1.;
        double step=graded ? (rest>=.25*r*k ? rest/k+.75*r :
                               r*std::sqrt(std::sqrt(4.*rest/(r*k)))) :
                             (rest>=.5*r*k ? rest/k+.5*r :
                               std::sqrt(2.*rest*r/k));
        double x=min(c.plan_stop+step,c.plan_stop+rest/
                       (c.plan_linear+3.*c.plan_web*sq(c.plan_stop)));
        for(int j=0;j<6;++j) {
            double u=max(0.,x-c.plan_stop);
            double z=u/r;
            double fraction=graded ? z*sq(z) : z;
            double scale=graded ? .25 : .5;
            double force=k*(u<r ? scale*u*fraction : u-(1.-scale)*r);
            double slope=k*min(1.,fraction);
            double q=c.plan_web*sq(x);
            double diff=x*(c.plan_linear+q)+force-f;
            x-=diff/(c.plan_linear+3.*q+slope);
        }
        return x;
    }

    double length(double f,bool rise) const {
        // Approximate a progressive cord, two-rate suspension and
        // uncertain yielding surface. Model parameters are controller
        // assumptions. Different dynamics are used for the plant.
        double d=2.*f/(600.+std::sqrt(360000.+1600000.*f));
        double light=min(f,.02438)/46.;
        double firm=max(0.,f-.02438)/7046.;
        double load=c.plan_surface*(rise ? 1. : c.plan_release)*std::sqrt(f);
        if(c.plan_web) {
            // Invert the cubic approximation. The physical axis uses
            // finite stretch and independent uncertain parameters.
            if(c.plan_support) {
                double k=c.plan_stop, slope=c.plan_web*sq(k);
                double rest=f-k*(c.plan_linear+slope);
                if(rest>0.) {
                    if(c.plan_grade) return d+c.plan_face*graded(f,rest)+load;
                    // Local tangent and quadratic support model, continued
                    // beyond its designed range as a feedforward estimate.
                    double a=c.plan_linear+3.*slope;
                    double b=c.plan_support/c.plan_ramp;
                    double x=k+2.*rest/(a+std::sqrt(sq(a)+2.*b*rest));
                    return d+c.plan_face*x+load;
                }
            }
            double q=std::sqrt(c.plan_linear/(3.*c.plan_web));
            // For B*x^3+A*x=f use x=2*q*sinh(u), q^2=A/(3B).
            // The triple-angle identity gives sinh(3u)=3f/(2Aq).
            double x=2.*q*std::sinh(std::asinh(3.*f/(2.*c.plan_linear*q))/3.);
            return d+c.plan_face*x+load;
        }
        return d+firm+c.plan_face*light+load;
    }

    void apply(double force,bool active,double measured,double position,double limit,
               double compression=-1.) {
        double f=max(0.,force);
        double old=prior;
        const double stroke=compression<0. ? f : compression;
        prior=stroke;
        if(!support || !active) match=force;
        else match+=lag*(force-match);
        if(c.plan_light) {
            // Estimate travel as the force rises from about 0.3 gf
            // to a settled one-gram touch. This is a conditional
            // observation of a load path, not a material label.
            if(!active || f<.001) {
                origin=false;
                probing=true;
                early=span_x=0.;
            } else if(probing && f>.012) {
                probing=false;
            } else if(probing && measured<=.003) {
                origin=true;
                early=position;
                press=max(0.,measured);
                span_x=0.;
            } else if(probing && origin && measured>=.007 &&
                      measured<=.012 && abs(measured-f)<.0007) {
                double estimate=length(measured,true)-length(press,true);
                double distance=position-early;
                if(estimate>1.e-5 && distance>0.) {
                    span_x=distance;
                    double value=1.+c.plan_light*(distance/estimate-1.);
                    scale+=.008*(clamp(value,.50,1.55)-scale);
                }
            }
        }
        if(!active || f<.001 || measured<.0015) {
            speed=support=0.;
            scale=1.;
            return;
        }
        if(c.plan_fit) {
            // Estimate the compliance ratio from recent encoder travel
            // versus predicted compression under the measured load.
            // Pause at light loads while the second spring engages.
            if(measured<.057 || !support) {
                encoder=position;
                historic=measured;
            } else {
                double dx=position-encoder;
                double model=length(measured,true)-length(historic,true);
                double update=model*(dx-scale*model)/(sq(model)+sq(.00006));
                scale=clamp(scale+adapt*update,.36,1.95);
                encoder+=span*dx;
                historic+=span*(measured-historic);
            }
        }
        support+=dt;
        if(support<.008) return;
        // Reject unscheduled steps. A missing reference cannot ask
        // this predictor to bridge more than one clock increment.
        double aim=0.;
        if(abs(stroke-old)<=c.plan_slew*dt) {
            aim=(length(stroke,stroke>old)-length(old,stroke>old))/dt;
        }
        aim=clamp(c.plan*scale*aim,-limit,limit);
        speed=clamp(speed+smooth*(aim-speed),-limit,limit);
    }
};
} // namespace touch
