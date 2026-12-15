#pragma once
#include "serial_arm.hpp"
#include <array>
#include <istream>
#include <ostream>

// Six independent coordinates. h and e are the arm's two joint angles.
// Each shaft is expressed at its gear output relative to its housing.
// The four shafts are ordered main h, main e, backup h, backup e.
namespace flex {
using limb::Pair;
using limb::Matrix;
using limb::Resistance;

struct Branch {
    double J=0.,ratio=0.,K=0.,gap=0.,C=0.;   // half of full clearance
    double torque=0.,delay=0.,rise=0.;
    double q=0.,w=0.,strain=0.,moment=0.;
    double heat=0.,slip=0.,max_force=0.,max_speed=0.;
    bool broken=false;
    void load(std::istream& in) {
        if(!(in>>J>>ratio>>K>>gap>>C>>torque>>delay>>rise)
           || !(J>0. && ratio>=1. && K>0. && gap>=0. && C>=0. &&
                torque>=0. && delay>=0. && rise>0.))
            throw std::invalid_argument("transmission assumptions");
    }
    double offset(double pos) const {
        double d=q-pos;
        return broken?0.:d-std::clamp(d,-gap,gap);
    }
    double compression(double pos)const {
        double x=offset(pos);
        return .5*K*x*x;
    }
    double spring(double pos,double speed,double dt) {
        double diff=w-speed;
        strain=offset(pos);
        double damping=strain*diff>0.?C*diff:0.;
        moment=K*strain+damping;
        heat+=damping*diff*dt;
        max_force=std::max(max_force,std::abs(moment));
        return moment;
    }
    double applied(double since) const {
        return torque*std::clamp((since-delay)/rise,0.,1.);
    }
    Resistance range(double u,double eta,double since) const {
        auto fr=Resistance::mesh(u,eta);
        double b=applied(since);
        return {fr.minus-b,fr.plus+b};
    }
    double turn(double next,double resistance,double since,double dt) {
        slip+=std::abs(next)*applied(since)*dt;
        q+=w*dt;
        w=next;
        max_speed=std::max(max_speed,std::abs(next));
        return resistance*next*dt;
    }
};

struct Arm: limb::Mechanism {
    // Include the absolute speed of each elbow shaft. If u is its
    // reduced angle, that speed is h' + ratio*u'. The housing term
    // J / ratio^2 is already included in body.hh by the mass inventory.
    std::array<Branch,4> path{};
    Pair elbow_cross{};
    double removed=0.,time=0.;
    int broken_mask=0,cut=-1;
    double cutoff=0.;
    void configure(std::istream& input,double frame_s) {
        if(!(input>>cut>>broken_mask) || cut< -1 || broken_mask<0 || broken_mask>15 ||
            (cut<0 && broken_mask))throw std::invalid_argument("power-loss scenario");
        cutoff=cut<0?1.e8:cut*frame_s;
        for(auto& t:path)t.load(input);
        elbow_cross={path[1].J/path[1].ratio,path[3].J/path[3].ratio};
        body.hh-=path[0].J+path[2].J;
        body.he-=elbow_cross.h+elbow_cross.e;
        body.ee-=path[1].J+path[3].J;
        body.check();
        for(double c:{1.,-1.}) {
            auto m=body.mass(c);
            reduced(m).solve({});
        }
    }
    Matrix reduced(Matrix m) const {
        double a=m.d/m.det();
        auto v=elbow_cross;
        return {path[1].J-a*v.h*v.h,-a*v.h*v.e,path[3].J-a*v.e*v.e};
    }
    double stored()const {
        double s=limb::Mechanism::stored();
        for(int j=0;j<4;++j) {
            auto& t=path[j];
            s+=.5*t.J*t.w*t.w+t.compression((j&1)?q.e:q.h);
        }
        return s+w.h*elbow_cross.dot({path[1].w,path[3].w});
    }
    double mismatch() const {
        return energy-loss-contact_loss-external-stored();
    }
    void disconnect() {
        for(int j=0;j<4;++j) {
            auto& t=path[j];
            if((broken_mask&(1<<j)) && !t.broken) {
                double dissipated=t.compression((j&1)?q.e:q.h);
                removed+=dissipated;
                loss+=dissipated;
                t.broken=true;
            }
        }
    }
    // Implicit sticking reaction at a single independent shaft.
    static double reaction(double p,Resistance r) {
        return std::clamp(p,r.minus,r.plus);
    }
    void move(Pair drive,Pair eta,Pair push,double dt,bool held) {
        double since=time+.5*dt-cutoff;
        if(since>=0. && broken_mask)disconnect();
        double ch=std::cos(q.h),ce=std::cos(q.e),se=std::sin(q.e);
        double cs=ch*ce-std::sin(q.h)*se;
        auto m=body.mass(ce);
        auto pull=body.bias(w,se,ch,cs);
        if(contact>0.) {
            double depth=body.height(q)-barrier;
            if(depth>0.) {
                auto jac=body.vertical(ch,cs);
                double speed=jac.dot(w);
                double viscous=damping*std::max(0.,speed);
                double force=depth*contact+viscous;
                contact_loss+=viscous*speed*dt;
                peak_force=std::max(peak_force,force);
                peak_penetration=std::max(peak_penetration,depth);
                pull=pull+jac*force;
            }
        }
        auto& a=path[0];auto& b=path[1];auto& c=path[2];auto& d=path[3];
        double before=a.heat+b.heat+c.heat+d.heat;
        double ta=a.spring(q.h,w.h,dt),tb=b.spring(q.e,w.e,dt);
        double tc=c.spring(q.h,w.h,dt),td=d.spring(q.e,w.e,dt);
        loss+=a.heat+b.heat+c.heat+d.heat-before;
        Pair f=Pair{ta+tc,tb+td}-pull-push;
        Pair free=held?Pair{}:m.solve(f);
        // Eliminate both joints. The two elbow shafts still share
        // their housing, so solve their two stick/slip states together.
        Matrix z=held?Matrix{b.J,0.,d.J}:reduced(m);
        Pair v{b.w,d.w};
        auto p=z*v+(Pair{drive.e-tb,-td}-elbow_cross*free.h)*dt;
        auto out=limb::stick(z,p,b.range(drive.e,eta.e,since),d.range(0.,1.,since),dt);
        Pair dv=out.speed-v;
        Pair delta=held?Pair{}:m.solve({f.h*dt-elbow_cross.dot(dv),f.e*dt});
        double ph=drive.h-ta+a.J*a.w/dt,pc=-tc+c.J*c.w/dt;
        double ra=reaction(ph,a.range(drive.h,eta.h,since));
        double rc=reaction(pc,c.range(0.,1.,since));
        energy+=(drive.h*a.w+drive.e*b.w)*dt;
        external+=push.dot(w)*dt;
        loss+=a.turn((ph-ra)*dt/a.J,ra,since,dt);
        loss+=b.turn(out.speed.h,out.reaction.h,since,dt);
        loss+=c.turn((pc-rc)*dt/c.J,rc,since,dt);
        loss+=d.turn(out.speed.e,out.reaction.e,since,dt);
        q=q+w*dt;
        w=w+delta;
        time+=dt;
    }
    void emit(std::ostream& output,int frame)const {
        output<<" "<<frame<<" "<<time<<" "<<removed;
        for(auto& t:path) {
            output<<" "<<t.q<<" "<<t.w<<" "<<t.moment<<" "<<t.heat<<" "<<t.slip
                  <<" "<<t.max_force<<" "<<t.max_speed;
        }
    }
};
} // namespace flex
