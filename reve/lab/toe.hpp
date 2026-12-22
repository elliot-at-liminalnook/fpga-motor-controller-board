#pragma once
#include <cstdio>
#include <cstring>
#include "landing.hpp"
// A sprung contact plate below the leg. This independent mechanical model
// receives shaft torque. No contact flags or plate measurements enter control.
namespace land {
struct Toe {
    double mass=0.,spring=0.,damping=0.,extension=0.;
    double deepest=0.,longest=0.,dissipated=0.,compression=0.,tension=0.;
    double check_force=0.,balance=0.,energy_diff=0.,strain=0.,height=0.;
};
inline thread_local Toe pad{};
extern "C" void shoe_parameters(double mass,double spring,double damping,double extension){
    pad=Toe{mass,spring,damping,extension};
}
extern "C" unsigned shoe_out(double *data,unsigned n){
    if(!data || n*sizeof(double)!=sizeof(Toe))return 1;
    std::memcpy(data,&pad,sizeof(pad));
    return 0;
}

struct Three:Physical {
    double plate,speed;
    double energy()const{
        return Physical::energy()+.5*r.ground*(sqr(positive(plate))-sqr(positive(x.foot)))+
               pad.mass*(.5*sqr(speed)-g*plate)+.5*pad.spring*sqr(x.foot-plate);
    }
    Three(Rig shape):Physical(shape),plate(x.foot),speed(x.down){
        if(!(pad.mass>0. && pad.spring>0. && pad.damping>=0. &&
            pad.extension>=0. && pad.extension<=1.))throw std::runtime_error("plate");
        initial=energy();
    }

    void next(double torque,double load,double h){
        double m=r.mass,f=r.foot,j=r.reflected(),b=j+.5*h*r.drag,t=pad.mass;
        double det=m*f+(m+f)*b,drive=torque*r.transform();
        double e=m*x.up+j*x.speed()+.5*h*(m*g+load-drive);
        double u=f*x.down-j*x.speed()+.5*h*(f*g+drive);
        double free_body=((f+b)*e+b*u)/det;
        double free_leg=(b*e+(m+b)*u)/det;
        double response=.5*h*(m+b)/det;
        double a=plate,dist=x.foot-a;
        double mid=0.,leg=0.,normal=0.,internal=0.,position=0.;
        // For either sign of the relative velocity, eliminate the plate
        // spring and both upper masses, then solve the unilateral ground.
        bool valid=false;
        for(int active=0;active<2;++active) {
            double dash=pad.damping*(active?1.:pad.extension);
            double z=dash+.5*h*pad.spring;
            double stiffness=z/(1.+z*response);
            double base=(pad.spring*dist+z*free_leg)/(1.+z*response);
            double inertia=t+.5*h*stiffness;
            double free_toe=(t*speed+.5*h*(t*g+base))/inertia;
            double mu=.5*h*h/inertia;
            double limit=a+h*free_toe;
            double y=limit;
            if(a>0.) {
                double damper=limit>a+mu*r.ground*a?r.compression/h:0.;
                y=(limit-mu*a*(.5*r.ground-damper))/(1.+mu*(.5*r.ground+damper));
            }
            if((a>0. && y<0.) || (a<=0. && limit>0.)){
                double hi=limit,lo=limit-mu*support(a,limit,h);
                for(int it=0;it<46;it++){
                    double test=.5*(hi+lo);
                    if(test+mu*support(a,test,h)>limit)hi=test;
                    else lo=test;
                }
                y=.5*(hi+lo);
            }
            normal=support(a,y,h);
            mid=free_toe-.5*h*normal/inertia;
            internal=base-stiffness*mid;
            leg=free_leg-response*internal;
            if((active && leg>=mid-1.e-12)||(!active && leg<=mid+1.e-12)){
                if(!(normal>=0. && std::abs(y-a-h*mid)<1.e-12))
                    throw std::runtime_error("shoe solve");
                position=y;
                valid=true;
                break;
            }
        }
        if(!valid)throw std::runtime_error("shoe sign");
        double body=free_body-.5*h*b/det*internal;
        double rel=leg-mid;
        double k=pad.damping*(rel>0.?1.:pad.extension);
        double old=energy();
        double loss=h*k*sqr(rel);
        // Check all three original force balances before any state is advanced.
        double ab=2.*(body-x.up)/h,al=2.*(leg-x.down)/h,at=2.*(mid-speed)/h;
        double legload=drive+r.drag*(body-leg)+j*(ab-al);
        pad.check_force=std::max({pad.check_force,
            std::abs(m*(ab-g)-load+legload),std::abs(f*(al-g)-legload+internal),
            std::abs(t*(at-g)-internal+normal),
            std::abs(pad.spring*(dist+.5*h*rel)+k*rel-internal)});
        force=normal;
        reaction=m*g+load-m*ab;
        x.body+=h*body;x.foot+=h*leg;
        plate=position;
        x.up=2.*body-x.up;x.down=2.*leg-x.down;speed=2.*mid-speed;
        work-=h*drive*(body-leg);
        external+=h*load*body;
        double friction=h*r.drag*sqr(body-leg);
        drag_loss+=friction;
        double ground_work=r.compression*positive(position-positive(a))*mid;
        ground_loss+=ground_work+loss;
        pad.dissipated+=loss;
        pad.compression=std::max(pad.compression,internal);
        pad.tension=std::max(pad.tension,-internal);
        pad.deepest=std::max(pad.deepest,x.foot-plate);
        pad.longest=std::max(pad.longest,plate-x.foot);
        pad.strain=std::max(pad.strain,.5*pad.spring*sqr(x.foot-plate));
        pad.height=std::max(pad.height,x.foot);
        balance=energy()-initial-work-external+drag_loss+ground_loss;
        pad.energy_diff=std::max(pad.energy_diff,std::abs(energy()-old-h*load*body+
                         h*drive*(body-leg)+loss+friction+ground_work));
        pad.balance=std::max(pad.balance,std::abs(balance));
        if(!std::isfinite(balance)||std::abs(balance)>1.e-7||pad.check_force>1.e-6) {
            std::fprintf(stderr,"plate step %u balance %.9g, force %.9g (%.9g %.9g %.9g %.9g)\n",
                stepped,balance,pad.check_force,m*(ab-g)-load+legload,f*(al-g)-legload+internal,
                t*(at-g)-internal+normal,pad.spring*(dist+.5*h*rel)+k*rel-internal);
            throw std::runtime_error("plate balance");
        }
        ++stepped;
    }
};
}
