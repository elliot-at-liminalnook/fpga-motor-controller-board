// Shutdown of a floating three-wire, star-connected motor into local C.
// Stationary two-axis flux and a convex ideal bridge. No control firmware.
#include "switched.hpp"
#include <limits>

namespace release_model {
using namespace switched;
constexpr C normal[6]={{1.,0.},{.5,rt},{-.5,rt},{-1.,0.},{-.5,-rt},{.5,-rt}};
constexpr C ray[6]={{rt,.5},{0.,1.},{-rt,.5},{-rt,-.5},{0.,-1.},{rt,-.5}};
struct Matrix {
    double a,b,d;
    C operator()(C i) const {
        return {a*i.real()+b*i.imag(),b*i.real()+d*i.imag()};
    }
    C solve(C x) const {
        return C(d*x.real()-b*x.imag(),a*x.imag()-b*x.real())/(a*d-b*b);
    }
    Matrix rise(double r,C n) const {
        return {a+r*n.real()*n.real(),b+r*n.real()*n.imag(),d+r*n.imag()*n.imag()};
    }
};
// argmin over x of .5*x'Hx-b'x+v*max_abs_phase(x)+z/2*max_abs_phase(x)^2.
// Diode current is the largest absolute leg current by symmetry of a balanced
// three-wire system. Six interiors, six two-phase boundaries and the origin.
C bridge(Matrix H,C b,double v,double z) {
    if(std::abs(b)<v*rt)return {};
    for(C n:normal) {
        C x=H.rise(z,n).solve(b-v*n);
        double u=dot(n,x);
        if(u>=0. && std::abs(dot(j*n,x))<=u/(2.*rt))return x;
    }
    double best=0.;
    C result{};
    for(C n:ray) {
        double drive=dot(n,b)-rt*v;
        if(drive<=0.)continue;
        double t=drive/(dot(n,H(n))+.75*z);
        if(drive*t>best) {
            best=drive*t;
            result=t*n;
        }
    }
    return result;
}
struct Shaft {
    double R,Lq,Lu,p,K;
    double h[4],offset[4];
    Matrix L(C axis) const {
        return Matrix{Lu,0.,Lu}.rise(Lq-Lu,axis);
    }
    C grad(double a) const {
        C g=rot(a);
        // A multiple of three has equal voltage on all leads and cancels.
        for(int z=0;z<4;z++) {
            int k=(z/2+1)*6+(z%2?1:-1);
            if(h[z]!=0.)g+=h[z]*rot((z%2?1.:-1.)*(k*a+offset[z]));
        }
        return (K/1.5)*g;
    }
    double line() const {return K*(1.+h[0]+h[1]+h[2]+h[3])/rt;}
    double torque(C x,C axis,C g,double shift=0.) const {
        C u=x*std::conj(axis);
        double sinc=std::abs(shift)<1.e-9?1.:std::sin(shift)/shift;
        return 1.5*(dot(x,g)+p*sinc*(Lq-Lu)*u.real()*u.imag());
    }
};
struct Path {
    double Cdc,esr,Vf,Ron,J;
    bool brake;
};
struct Start {
    double a,w,v;
    C i;
};
struct Progress {
    double bus,peak,phase,dc,high,low,age,active,abs_impulse,reverse,action,drive,heat,
           diode,rail,field,stored,damping,delta,last,watt,braking,mech,mech_error;
};
struct Record {
    double t,angle,omega,shaft,A,B,D,volts,link,amps,torque,energy,heat,dc,loss;
};
int run(Shaft s,Path h,Start u,double dt,unsigned n,Record *out,unsigned stride,
         double *score) {
    C axis=rot(u.a),current=u.i;
    Matrix old=s.L(axis);
    double thrust=s.torque(current,axis,s.grad(u.a));
    double fld=.75*dot(current,old(current));
    double vc=u.v,omega=u.w,phase0=top(current),angle=u.a;
    double position=0.;
    double initial_link=h.brake?0.:phase0,applied=vc+h.esr*initial_link;
    Progress v{vc,applied,phase0,initial_link,thrust,thrust,0.,0.,0.,0.,0.,0.,0.,0.,0.,
               fld,0.,0.,0.,phase0,0.,0.,0.,0.};
    unsigned saved=0;
    auto logger=[&](double time,double bus,double link,double force){
        auto x=phase(current);
        out[saved++]={time,angle,omega,position,x[0],x[1],x[2],bus,vc,link,force,
                 v.field,v.heat,v.stored,v.diode+v.rail};
    };
    if(stride)logger(0.,applied,initial_link,thrust);
    for(unsigned k=1;k<=n;k++) {
        double d=dt*omega*s.p;
        double a=angle+.5*d;
        C middle=rot(a);
        C grad=s.grad(a);
        C axis_next=rot(angle+d);
        Matrix next=s.L(axis_next);
        // i[k] is the endpoint. Multiply the winding law by dt.
        Matrix H=next;
        H.a+=dt*(s.R+h.Ron);
        H.d+=dt*(s.R+h.Ron);
        C b=old(current)-dt*omega*grad;
        C x=h.brake ? H.solve(b) :
              bridge(H,b,dt*(2./3.)*(vc+2.*h.Vf),dt*(2./3.)*(h.esr+dt/h.Cdc));
        double peak=top(x);
        double dc=h.brake?0.:peak;
        double day=dt*dc/h.Cdc;
        vc+=day;
        double terminal=vc+h.esr*dc;
        double torque=s.torque(x,middle,grad,d);
        double inst=s.torque(x,axis_next,s.grad(angle+d));
        double dtau=dt*torque;
        double field=.75*dot(x,next(x));
        // Identity with backward Euler: electromagnetic work at the new
        // current plus a positive loss from the change in current. Track
        // that artificial loss separately from physical dissipation.
        double drive=omega*dtau;
        double delta=h.J>0.?dtau/h.J:0.;
        v.damping+=.75*dot(x-current,old(x-current))+.5*h.Cdc*day*day;
        v.heat+=1.5*dt*s.R*std::norm(x);
        v.diode+=1.5*dt*h.Ron*std::norm(x)+2.*h.Vf*dt*dc;
        v.rail+=dt*h.esr*dc*dc;
        v.drive+=drive;
        v.mech_error+=.5*h.J*delta*delta;
        v.stored=.5*h.Cdc*(vc-u.v)*(vc+u.v);
        v.field=field;
        v.delta=std::max(v.delta,std::abs(v.drive+v.heat+v.diode+v.rail+v.stored+field+v.damping-fld));
        v.phase=std::max(peak,v.phase);
        v.dc=std::max(dc,v.dc);
        v.high=std::max(inst,v.high);
        v.low=std::min(inst,v.low);
        v.action+=dtau;
        v.abs_impulse+=std::abs(dtau);
        v.reverse+=std::max(-dtau,0.);
        v.braking+=std::max(-drive,0.);
        v.watt=std::max(v.watt,-omega*torque);
        if(peak>.01)v.age=dt*k;
        if(peak>0.)v.active+=dt;
        v.peak=std::max(terminal,v.peak);
        v.last=peak;
        v.bus=vc;
        position+=dt*omega;
        angle+=d;
        omega+=delta;
        current=x;
        old=next;
        bool end=peak==0. && !h.brake && s.line()*std::abs(omega)<vc+2.*h.Vf;
        if(stride && (k%stride==0 || k==n || end))logger(k*dt,terminal,dc,inst);
        if(end) {
            position+=(n-k)*dt*omega;
            break;
        }
    }
    v.mech=.5*h.J*(omega-u.w)*(omega+u.w);
    const double row[]={v.bus,v.peak,v.phase,v.dc,v.high,v.low,v.age,v.active,v.abs_impulse,
        v.reverse,v.action,v.drive,v.heat,v.diode,v.rail,v.field,v.stored,v.damping,v.delta,
        v.last,v.watt,v.braking,v.mech,v.mech_error,omega,position,fld,thrust};
    for(double value:row)if(!std::isfinite(value))return -1;
    std::copy(row,row+28,score);
    return int(saved);
}
extern "C" int disconnect(const double *p,double step,unsigned count,double *values,
                       Record *trace,unsigned stride) {
    if(!p || !values || (stride && !trace) || !(step>0.) || !count)return -2;
    Shaft s{p[0],p[1],p[2],p[3],p[4],{p[5],p[7],p[9],p[11]},{p[6],p[8],p[10],p[12]}};
    Path h{p[13],p[14],p[15],p[16],p[17],p[18]!=0.};
    Start start{p[19],p[20],p[21],C(p[22],p[23])*rot(p[19])};
    return run(s,h,start,step,count,trace,stride,values);
}
}
