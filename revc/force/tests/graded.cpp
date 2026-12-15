// Export local substep work and predicted displacement to a separate
// quadrature in Python. No simulator feedback is used as truth.
#include "../bench/face.hpp"
#include "../bench/travel.hpp"
#include <cstdio>

int main() {
    touch::World w{};
    touch::Loop c{};
    w.face_stiff=c.plan_support=180000.;
    w.face_grade=c.plan_grade=1.;
    w.face_ramp=c.plan_ramp=.0003;
    w.face_knee=c.plan_stop=.00019;
    c.plan_web=900.e6;
    c.plan_linear=25.;
    c.plan_face=1.;
    touch::Face cover(w,.00005);
    touch::Planner model(c);
    const double levels[]={-.00015,0.,.000001,.00021,.0003,.00031,.00072};
    for(double a:levels) for(double b:levels) {
        double r=cover.backing(a,b,b-a);
        double e=cover.stored(b+w.face_knee);
        std::printf("substep %.17g %.17g %.17g %.17g\n",a,b,r,e);
    }
    for(double step : {-1.e-14,-1.e-11,1.e-14,1.e-11}) {
        double a=w.face_ramp-.47*step;
        double b=a+step;
        double residual=cover.backing(a,b,step)-w.face_stiff*(.5*(a+b)-.75*w.face_ramp);
        std::printf("cross %.17g %.17g\n",step,residual);
    }
    for(double ratio : {.99999999999,1.,1.00000000001}) {
        double x=c.plan_stop;
        double force=ratio*x*(c.plan_linear+x*x*c.plan_web);
        c.plan_grade=0.;
        double u=model.length(force,true);
        c.plan_grade=1.;
        double v=model.length(force,true);
        std::printf("turn %.17g %.17g %.17g\n",force,u,v);
    }
    for(int z=0;z<=160;++z) {
        double force=std::pow(10.,z/32.-3.);
        double result=model.length(force,true);
        c.plan_grade=2.;
        double uniform=model.length(force,true);
        c.plan_grade=1.;
        std::printf("uniform %.17g %.17g\n",force,uniform);
        std::printf("motion %.17g %.17g\n",force,result);
    }
}
