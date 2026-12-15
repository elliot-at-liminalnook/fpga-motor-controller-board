#include "../plant/serial_arm.hpp"
#include <iostream>
#include <stdexcept>

using namespace limb;
static void close(double x,double y,double cap=1.e-9) {
    if(!(std::abs(x-y)<=cap))throw std::logic_error("independent arm check");
}
int main() {
    // Independent point masses at the elbow and tip, no rotor contributions.
    const double a=.24,b=.16,h=2.,t=.9;
    Geometry g{a*a*h+(a+b)*(a+b)*t,t*b*(a+b),t*b*b,
               9.80665*(a*h+t*(a+b)),9.80665*t*b,a,b};
    g.check();
    unsigned positions=0,friction=0;
    for(double hq:{-.7,0.,1.})for(double eq:{-2.,-.5,0.,.81,2.3})
      for(double hw:{-2.,0.,1.})for(double ew:{-3.,.1,1.4}) {
        double q=hq+eq,w=hw+ew;
        Pair v{hw,ew};
        // Cartesian velocities and accelerations, projected on joint axes.
        Pair p{-a*std::sin(hq),a*std::cos(hq)},r{-b*std::sin(q),b*std::cos(q)};
        double z=(p*hw+r*w).dot(p*hw+r*w)*t+h*a*a*hw*hw;
        close(v.dot(g.mass(std::cos(eq))*v),z);
        Pair acc{27.,-12.};
        Pair elbow=p*acc.h-Pair{a*std::cos(hq),a*std::sin(hq)}*(hw*hw);
        Pair wrist=elbow+r*(acc.h+acc.e)-Pair{b*std::cos(q),b*std::sin(q)}*(w*w);
        wrist.e+=9.80665;elbow.e+=9.80665;
        Pair tau=g.mass(std::cos(eq))*acc+g.bias(v,std::sin(eq),std::cos(hq),std::cos(q));
        close(tau.h,elbow.dot(p)*h+wrist.dot(p+r)*t);
        close(tau.e,wrist.dot(r)*t);
        ++positions;
    }
    for(double b0:{-1.,-.5,0.,1.,2.}) {
        Matrix m=g.mass(std::cos(b0));
        for(double u:{-10.,0.,9.})for(double k:{-8.,0.,7.})
          for(double ph:{-.3,-.01,0.,.02,.3})for(double pe:{-.2,-.01,0.,.01,.2}) {
            Resistance x=Resistance::mesh(u,.9),y=Resistance::mesh(k,.8);
            Pair p{ph,pe};
            auto s=stick(m,p,x,y,.01);
            Pair check=m*s.speed+s.reaction*.01;
            close(p.h,check.h);close(p.e,check.e);
            if(s.speed.h)close(s.reaction.h,x.moving(s.speed.h));
            else if(!x.possible(s.reaction.h))throw std::logic_error("shoulder stick");
            if(s.speed.e)close(s.reaction.e,y.moving(s.speed.e));
            else if(!y.possible(s.reaction.e))throw std::logic_error("elbow stick");
            if(s.speed.dot(s.reaction)<-1.e-15)throw std::logic_error("friction drove joint");
            ++friction;
        }
    }
    Mechanism arm;
    arm.body=g;
    for(int j=0;j<1000;j++)arm.advance({g.gh,g.ge},{.9,.8},{},.00001);
    close(arm.q.h,0.);close(arm.q.e,0.);close(arm.stored(),0.);
    for(double dt:{20.e-6,10.e-6,5.e-6}) {
        Mechanism item;
        item.body=g;
        for(int j=0;j<std::lround(.04/dt);j++)item.advance({0.,0.},{.9,.8},{},dt);
        close(item.stored(),0.,.0007);
    }
    std::cout<<positions<<" Cartesian points, "<<friction<<" friction balances, hold and gravity\n";
}
