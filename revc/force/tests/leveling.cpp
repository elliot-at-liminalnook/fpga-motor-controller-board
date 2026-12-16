// Independent tests of guide work, stale optics and sign conventions.
#include <cassert>
#include <cmath>
#include <cstring>
#include <stdexcept>
#include <vector>
using std::abs;
static constexpr double dt=.00005;
void require(bool ok,const char *name){if(!ok)throw std::invalid_argument(name);}
double clamp(double v,double a,double b){return v<a?a:v>b?b:v;}
bool whole(double v,double a,double b){return v>=a&&v<=b&&v==std::round(v);}
double sq(double x){return x*x;}
#include "../leveling.hpp"

int main(){
    const double um=1.e-6;
    for(double sign:{1.,-1.}){
        CarriageDrag drag;
        double work=0.;
        for(double shift:{7.,8.,20.,-15.,-10.,-28.,41.,-5.,9.,-31.,4.}){
            const double x=sign*shift*um, old=drag.force;
            double quadrature=0.;
            for(int i=0;i<40000;++i)
                quadrature+=clamp(old+2000.*x*(i+.5)/40000.,-.030,.030)/40000.;
            const double first=drag.average(x,.030,false);
            assert(old==drag.force && first==drag.average(x,.030,true));
            assert(std::abs(first-quadrature)<1.e-10);
            work+=x*quadrature;
            assert(std::abs(work-drag.rest-drag.loss)<1.e-13);
            assert(drag.loss>=0. && drag.rest>=0.);
        }
    }
    auto& p=specimen;
    p.pitch=8.*um;p.gain_a=p.gain_b=1.;p.distance=.060;p.span=.060;
    p.sample=160.;p.lag=120.;p.pause=500.;p.freeze=320.;p.ride=1.;
    Target camera{};
    for(int i=0;i<1000;++i){
        camera.sense(i,0.,i*um,2.*um*i,i*um,{});
        auto& a=camera.current;
        if(i<120)assert(a.stamp==-1);
        else {
            int stamp=std::min(480,160*((i-120)/160)), last=std::min(160,stamp);
            assert(a.stamp==stamp);
            assert(abs(a.index-stamp*um)<1.e-12);
            assert(abs(a.a-3.*last*um)<1.e-12 && abs(a.b+last*um)<1.e-12);
        }
    }
    p.support=1.;p.taper=0.;p.lead=.0008;p.enabled=1.;p.start=0.;p.active_end=10000.;
    p.rate=10.;p.nominal_R=4.6;p.nominal_k=2.22;p.gain_p=2200.;
    for(double sign:{1.,-1.}){
        LevelLoop q;
        ReportedPose view{-.0005*sign,.0005*sign,0.,0};
        double command=q.ask(0,view,1.76,1.77,0.,0.,4.5,true);
        assert(q.stop<0 && command*sign<0. && abs(q.reference+sign*5.e-3*dt)<1.e-10);
        for(int j=1;j<480;++j){
            q.ask(j,view,1.76,1.77,0.,0.,4.5,true);
            assert(q.stop<0);
        }
        assert(q.ask(481,view,1.76,1.77,0.,0.,4.5,true)==0.);
        assert(q.stop==481 && q.reason==2);
        view.stamp=482;
        assert(q.ask(482,view,1.76,1.77,0.,0.,4.5,true)==0. && q.stop==481);
    }
    // Equal readings at the two heads are consistent with a parked
    // carriage. A frozen image alone cannot prove a stationary article.
    p.temperature=30.;
    for(int j=0;j<101;++j)p.curve[j]=j*.02;
    for(int k=-120;k<=120;++k){
        double position=.00005*k;
        assert(std::abs(p.coupling(position)-clamp(1.+200.*position,0.,2.))<1.e-12);
    }
}
