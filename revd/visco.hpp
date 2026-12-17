#pragma once
// A separate grasp law for D. The same controller and normal-force models
// interact with two rate-dependent surfaces. Axes use SI units.
namespace revd {
using touch::require;

struct Layer {
    double equilibrium;
    double rates[7]; // inverse relaxation times (1/s)
    double k[7];
    double object_ratio;
    double slopeL,slopeR; // assembly-dependent modulus multipliers
    double length,heal; // optional weakening distance and recovery time
};

class Patch {
    struct State {
        double arm[7]{},x=0.,f=0.,energy=0.;
        int sliding=0;
        double strength=1.;
    };
    State old{},next{};
    double k,modulus,inv,kin,fac[7]{},spring[7]{},elastic[7]{},length,heal;
public:
    double slip=0.,heat=0.,force=0.,algorithmic=0.;
    int starts=0;
    Patch(const Layer& a,double scale,double ko,double kinetic,double dt)
        :k(a.equilibrium*scale),modulus(k),inv(1./(ko*a.object_ratio)),kin(kinetic),
         length(a.length),heal(a.heal>0. ? dt/a.heal:0.) {
        require(length>=0. && ((length>0.)==(heal>0.)),"weakening law");
        require(k>0. && inv>0. && kin>0. && kin<=1. && dt>0.,"material domain");
        for(int j=0;j<7;++j) {
            require(a.rates[j]>0. && a.k[j]>=0.,"negative Maxwell strength");
            fac[j]=1./(1.+dt*a.rates[j]);
            spring[j]=a.k[j]*scale;
            elastic[j]=fac[j]*spring[j];
            modulus+=elastic[j];
        }
    }
    double stored() const {return old.energy;}
    double travel() const {return old.x;}
    double predict(double delta,double cap) {
        // Backward Euler branches, elastic substrate in series. Slip at
        // the interface is determined by a return to the friction cone.
        double start=k*old.x;
        for(int j=0;j<7;++j) start+=fac[j]*old.arm[j];
        double trial=(start+modulus*(delta+inv*old.f))/(1.+modulus*inv);
        int sign=(trial>0.)-(trial<0.);
        double bound=length?cap*(kin+(1.-kin)*old.strength):(sign==old.sliding?kin:1.)*cap;
        next.sliding=(std::abs(trial)>bound && cap>0.)?sign:0;
        force=std::abs(trial)>bound ? (length?sign*bound:sign*cap*kin) : trial;
        double dx=(force-start)/modulus;
        double interface=delta-dx-(force-old.f)*inv;
        slip=next.sliding ? interface:0.;
        // Rate sensitivity screen, NOT calibrated to a particular pad.
        // Exact state evolution for constant plastic speed over this step.
        if(length) {
            double decay=heal+std::abs(slip)/length;
            double eq=heal/decay;
            next.strength=eq+(old.strength-eq)*std::exp(-decay);
            require(next.strength>=-1.e-12 && next.strength<=1.+1.e-12,"friction state");
        }
        next.f=force;
        next.x=old.x+dx;
        next.energy=.5*(k*next.x*next.x+inv*force*force);
        algorithmic=.5*(k*dx*dx+inv*(force-old.f)*(force-old.f));
        heat=force*interface;
        for(int j=0;j<7;++j) if(spring[j]) {
            double f=next.arm[j]=fac[j]*old.arm[j]+elastic[j]*dx;
            next.energy+=.5*f*f/spring[j];
            heat+=f*f/spring[j]*(1./fac[j]-1.);
            algorithmic+=.5*(f-old.arm[j])*(f-old.arm[j])/spring[j];
        }
        // Mechanical work equals stored energy plus Maxwell loss, interface
        // work and the discretization loss. Check the identity directly.
        require(cap>=0. && heat>=-1.e-10 && std::abs(force)<=cap+1.e-10 &&
            std::abs(force*delta-next.energy+old.energy-heat-algorithmic)<1.e-10,
            "patch energy");
        return force;
    }
    void commit() {starts+=(next.sliding && old.sliding!=next.sliding);old=next;}
};

struct Cylinder {
    double radius,inertia,viscous;
    // Position is rim travel R*angle. Inertia ratio is I/(m*R^2).
    // Moving upward on the right decreases deformation at that face.
    double speed(double mass,double dt,double start,double difference) const {
        double effective=mass*inertia;
        return (start*(effective-.5*dt*viscous)+dt*difference)/(effective+.5*dt*viscous);
    }
};

class Slide {
    const touch::Object& obj;
    Cylinder disk;
    double h,m,tap=0.,v=0.,x=0.,z=0.,u=0.;
    Patch l,r;
    touch::Capture out{};
public:
    double numerical=0.,guide_J=0.,rim=0.,rate=0.,angular_J=0.;
    double switches() const {return l.starts+r.starts;}
    Slide(const touch::Object& o,const touch::Shear& a,const touch::Shear& b,const Layer& mat,
          Cylinder roll={})
        :obj(o),disk(roll),h(study::dt/o.refine),m(o.mass),
         l(mat,mat.slopeL,a.stiffness,a.kinetic,h),
         r(mat,mat.slopeR,b.stiffness,b.kinetic,h) {
        require(m>=.01 && m<=1. && o.refine>=1. && o.refine<=64. && floor(o.refine)==o.refine,
                "object data");
        require((disk.radius==0. && disk.inertia==0. && disk.viscous==0.) ||
              (disk.radius>=.003 && disk.radius<=.12 && disk.inertia>=.2 && disk.inertia<=1.
                && disk.viscous>=0. && disk.viscous<=50.), "rolling object domain");
    }

    touch::Capture move(const touch::Motion& y,double left,double right,
                        double guide_l=0.,double guide_r=0.) {
        double step=(y.lift-tap)/obj.refine;
        double dl=guide_l/obj.refine,dr=guide_r/obj.refine;
        out.floor=out.shear_a=out.shear_b=0.;
        for(int t=0;t<int(obj.refine);++t) {
            double next=0.,dz=h*v,turn=h*rate,after=rate;
            double weight=m*obj.weight+y.down;
            int iter=0;
            for(;;) {
                double f=l.predict(step+dl-dz+turn,y.mu_a*left)+r.predict(step+dr-dz-turn,y.mu_b*right);
                next=v+(f-weight)*h/m;
                double inc=std::max(-z,(next+v)*.5*h);
                if(disk.radius) after=disk.speed(m,h,rate,r.force-l.force);
                double arc=.5*h*(after+rate);
                if(std::abs(inc-dz)<2.e-15 && std::abs(arc-turn)<2.e-15) break;
                require(++iter<40,"inconsistent rate-dependent slip");
                dz=inc;
                turn=arc;
            }
            if(disk.radius) {
                double arc=.5*h*(after+rate);
                rim+=arc;
                out.heat_J+=disk.viscous*arc*arc/h;
                rate=after;
            }
            double up=l.force+r.force;
            if(z+.5*h*(v+next)<0.) {
                out.floor+=(weight-up-m*v/h)/obj.refine;
                out.ground_J+=.5*m*v*v-(up-weight)*z;
                z=v=0.;
            } else {
                z+=.5*h*(v+next);
                v=next;
            }
            out.shear_a+=l.force/obj.refine;
            out.shear_b+=r.force/obj.refine;
            out.slip_a+=l.slip;
            out.slip_b+=r.slip;
            out.heat_J+=l.heat+r.heat;
            numerical+=l.algorithmic+r.algorithmic;
            out.disturbance_J-=y.down*dz;
            out.arm_J+=step*up;
            guide_J+=dl*l.force+dr*r.force;
            l.commit();
            r.commit();
        }
        tap=y.lift;
        double a=(left-right-obj.viscous*u)/(m+study::dt*.5*obj.viscous);
        x+=study::dt*(u+study::dt*.5*a);
        u+=study::dt*a;
        out.vertical_J=.5*m*v*v+m*obj.weight*z+l.stored()+r.stored();
        if(disk.radius) {
            angular_J=.5*m*disk.inertia*rate*rate;
            out.vertical_J+=angular_J;
        }
        out.balance_J=out.arm_J+guide_J+out.disturbance_J-out.vertical_J-out.heat_J-out.ground_J-numerical;
        out.bulk_a=l.travel();out.bulk_b=r.travel();
        out.center=x;out.lateral=u;out.height=z;out.speed=v;
        return out;
    }
};
} // namespace revd
