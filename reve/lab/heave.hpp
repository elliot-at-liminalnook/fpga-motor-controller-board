#pragma once
// Passive continuation after the last complete commanded time slice.
// Only the physical model receives the unmeasured state of the winding.
#include "passive.cpp"
#include "landing.hpp"
#include <type_traits>

namespace heave {
using land::Physical;
using land::positive;
using land::sqr;
using switched::C;
using switched::top;
using switched::dot;
using release_model::bridge;
using release_model::Matrix;
using rotary::need;
using rotary::load;
using rotation::tick;

struct Design {
    double delay,gap,stiffness,resistance,capacitor,esr,diode,switch_R,slices,substeps;
};
struct Start {
    double body,foot,up,down,q,u,volts,resistance,Lq,Lu;
};
struct Series {
    double y,z,up,down,stroke,force,reaction,load,energy,drag,external,foot_loss,
           body_loss,spring,tip,rotor_J,heat,winding,store,discrete,electric,slip,mechanical,
           current,tail,high,applied,anchor,pad_power,friction;
};

inline double spring(double a,double b,double k){
    if(a<=0. && b<=0.)return 0.;
    if(a>=0. && b>=0.)return .5*k*(a+b);
    return .5*k*(sqr(positive(b))-sqr(positive(a)))/(b-a);
}
inline double engage(Physical &p,double h,double assist,double burden,
                   double anchor,double K,double damping,double *lost) {
    double a=p.x.displacement();
    auto prev=p;
    double push=K*positive(a-anchor),err=0.;
    // Use displacement as spring work coordinate. The mechanical solver
    // handles gravity, ground and both viscous terms implicitly.
    for(unsigned j=0;j<12;j++){
        p=prev;
        p.next(assist+push/p.r.transform(),burden,h);
        double b=p.x.displacement();
        double exact=spring(a-anchor,b-anchor,K);
        err=exact-push;
        if(std::abs(err)<1.e-8){
            double rate=(b-a)/h;
            *lost+=h*damping*sqr(rate);
            return push+damping*rate;
        }
        push=exact;
    }
    throw std::runtime_error("transfer work");
}
template<class Attachment=std::nullptr_t>
inline int run(const rotary::Motor &motor,const land::Rig &r,const Design &d,
               const Start &u,int elapsed,int duration,double *events,int *stop,
               Attachment special=nullptr){
    need(u.Lq>0. && u.Lq==u.Lu && u.volts>0. && u.resistance>0. && d.capacitor>0. &&
        d.resistance>=0. && d.stiffness>=0. && d.stiffness<=50000. &&
        d.delay>=0. && d.diode>0. && d.esr>=0. && d.switch_R>=0. &&
        d.substeps>=1. && d.substeps<=16. && d.slices>=20. && d.slices<=5000.,
         "passive design");
    Physical p(r);
    p.x={u.body,u.foot,u.up,u.down};
    p.initial=p.energy();
    double f=r.transform();
    auto pose=motor.at(motor.initial-f*p.x.displacement(),-f*p.x.speed());
    C i=C(u.q,u.u)*C(pose.x,pose.y);
    double field=.75*u.Lq*std::norm(i);
    double bound=motor.K*motor.thermal/switched::rt;
    for(const auto &term:motor.ripple)
        bound+=motor.K*motor.thermal*std::abs(term[1])/switched::rt;
    double W=0.,loss=0.,numeric=0.,dc=u.volts,shift=0.,stored=0.,friction=0.;
    double K=0.,damper=0.,anchor=0.,tail=0.;
    *stop=0;
    for(int j=0;j<duration;j++) {
        int frame=elapsed+j;
        double load=frame>=20.*r.load_ms && frame<20.*r.load_end?r.body_load:0.;
        if(j==int(d.delay)){
            // Install at zero strain. A later engagement cannot create
            // spring energy at the displacement already traversed.
            K=d.stiffness;damper=d.resistance;
            anchor=std::max(d.gap,p.x.displacement());
            p.r.drag=r.drag+damper;
        }
        double peak=top(i),high=dc+d.esr*peak;
        double floor=0.,reaction=-1.e12,aux=0.,effort=0.,guard=0.;
        double dt=0.;
        while(dt<tick-1.e-16){
            double x=p.x.displacement(),speed=-f*p.x.speed();
            double offset=p.work;
            bool active=i!=C{} || std::abs(speed)*bound>=dc+2.*d.diode;
            double h=std::min(tick-dt,tick/(active?d.slices:d.substeps));
            double torque=0.;
            if(active){
                auto mid=motor.at(motor.initial-f*x+.5*h*speed,speed);
                C g(mid.A,mid.B);
                double den=u.Lq+h*(u.resistance+d.switch_R);
                C next=bridge(Matrix{den,0.,den},u.Lq*i-h*speed*g,
                    h*(2./3.)*(dc+2.*d.diode),h*(2./3.)*(d.esr+h/d.capacitor));
                double amps=top(next);
                double change=h*amps/d.capacitor;
                dc+=change;
                torque=1.5*dot(g,next);
                W+=h*speed*torque;
                numeric+=.75*u.Lq*std::norm(i-next)+.5*d.capacitor*sqr(change);
                loss+=h*(1.5*(u.resistance+d.switch_R)*std::norm(next)+
                            2.*d.diode*amps+d.esr*sqr(amps));
                i=next;
                peak=std::max(peak,amps);
                high=std::max(high,dc+d.esr*amps);
                if(amps>.01)tail=j*tick+dt+h;
            }
            double pad=0.,increment=0.;
            if constexpr(std::is_same_v<Attachment,std::nullptr_t>){
                pad=engage(p,h,torque,load,anchor,K,damper,&friction);
            }else{
                // A friction device supplies an external torque. Its
                // heat is separate from the rack's viscous drag.
                double old=friction;
                pad=special->move(p,tick*j+dt,h,torque,load,friction);
                increment=friction-old;
            }
            double delta=p.x.displacement()-x;
            // Separate work actually delivered from shaft work in the
            // electrical approximation.
            shift+=-torque*(f*delta+speed*h);
            double next=.5*K*sqr(positive(p.x.displacement()-anchor));
            double error=(p.work-offset)+torque*f*delta+next-stored+increment;
            guard+=error;
            stored=next;
            if(std::abs(pad)>std::abs(aux))aux=pad;
            effort=std::max(effort,std::abs(pad*delta/h));
            floor=std::max(floor,p.force);reaction=std::max(reaction,p.reaction);
            dt+=h;
        }
        double cap=.5*d.capacitor*(dc-u.volts)*(dc+u.volts);
        double magnetic=.75*u.Lq*std::norm(i);
        double electrical=cap+numeric+loss+W+magnetic-field;
        double drag=p.drag_loss;
        if constexpr(!std::is_same_v<Attachment,std::nullptr_t>)drag+=friction;
        double mechanical=p.energy()-p.initial+stored+p.ground_loss+drag-p.external-W-shift;
        need(std::abs(guard)<1.e-8 && std::abs(mechanical)<1.e-7 &&
            std::abs(electrical)<1.e-8,"post trip energy");
        Series a{p.x.body,p.x.foot,p.x.up,p.x.down,p.x.displacement(),floor,reaction,aux,
            p.energy(),drag,p.external,p.ground_loss,friction,stored,field,W,loss,magnetic,
            cap,numeric,electrical,shift,mechanical,peak,tail,high,dc,anchor,effort,r.drag};
        std::memcpy(events+j*sizeof(a)/sizeof(double),&a,sizeof(a));
        if(a.stroke>.065 || a.stroke<-.005){
            *stop=a.stroke>.065?1:2;return j+1;
        }
    }
    return duration;
}
}

extern "C" int heave_run(const double *rotor,int a,const double *rig,int b,const double *design,
           int c,const double *initial,int e,int elapsed,int length,double *waves,int k,int *stop) {
    try{
        if(length<=0 || length>80000 || elapsed<0 || k*sizeof(double)!=sizeof(heave::Series))return -2;
        return heave::run(rotary::load<rotary::Motor>(rotor,a),rotary::load<land::Rig>(rig,b),
            rotary::load<heave::Design>(design,c),rotary::load<heave::Start>(initial,e),
            elapsed,length,waves,stop);
    }catch(const std::exception& ex){
        std::fprintf(stderr,"post trip problem %s\n",ex.what());return -1;
    }
}
