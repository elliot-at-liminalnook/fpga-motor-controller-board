// Rotate the observation into the object's own frame. This calculation
// knows neither the horizontal correction formula nor the moment model.
#include <cassert>
#include <cmath>
#include <cstring>
#include <stdexcept>
#include <vector>
struct World {double pad;};
void require(bool c,const char *p){if(!c)throw std::invalid_argument(p);}
double sq(double x){return x*x;}
const double dt=.00005;
struct Plane {
    double s,c;
    Plane(double angle):s(std::sin(angle)),c(std::cos(angle)){}
};
#include "../turning.hpp"
int main(){
    constexpr double J=.0003;
    for(int sign:{1,-1})for(double tilt:{-.02,.0,.035})
    for(double dx:{-.002,.0,.00028})for(double dz:{-.001,.0005})
    for(double bias:{-.001,.001})for(double h:{-.01,.01})for(double spin:{-.09,.0,.04}){
        loosen(1,.001,.030,bias,h,J);
        Side pad;
        Plane normal(tilt+sign*spin);
        double adjust=pad.locate(sign,tilt,normal,dx,dz);
        auto test=[&](double theta,double n,double q){
            const double ref=-sign*.030-bias;
            const double x=ref+sign*dx;
            const double z=-h+dz;
            const double a=x*std::cos(theta)+z*std::sin(theta)-ref;
            const double b=z*std::cos(theta)-x*std::sin(theta)+h;
            return n*(sign*a*std::cos(tilt)+b*std::sin(tilt))
                 + q*(b*std::cos(tilt)-sign*a*std::sin(tilt));
        };
        assert(std::abs(test(spin,1.,0.)-((dx-adjust)*normal.c+normal.s*dz))<1.e-15);
        const double e=1.e-5;
        auto slope=[&](double n,double q){return (test(spin+e,n,q)-test(spin-e,n,q))/(2*e);};
        assert(std::abs(slope(0.,1.)-pad.shear)<1.e-10);
        for(double q:{-1.77,0.,1.77}){
            const double torque=sign*pad.torque(normal.c*4.5-normal.s*q,normal.s*4.5+normal.c*q);
            assert(std::abs(torque+slope(4.5,q))<1.e-10);
        }
    }
    loosen(1,.001,.030,0.,0.,J);
    Rotating body;
    body.start(.0009999);
    body.a.x=body.b.x=-.03;
    body.predict(dt,4.,1.,4.,2.);
    body.accept(dt);
    assert(!body.released && body.angle==0. && body.omega==0.);
    for(int i=0;i<1000;++i){
        body.start(i==0?.001:.0003);
        body.predict(dt,4.,1.,4.,2.);
        body.accept(dt);
        double t=(i+1)*dt;
        assert(body.released && std::abs(body.omega-t*.03/J)<1.e-11);
        assert(std::abs(body.angle-.5*t*t*.03/J)<1.e-12);
        assert(std::abs(body.work-.03*body.angle)<1.e-12);
    }
}
