// Independent check. No controller or other plant headers. Integrate the
// flux linkage from currents on three wires in the stator frame. Recompute
// currents and force directly using a position-dependent inductance matrix.
#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>
#include <vector>
namespace independent {
using Triple=std::array<double,3>;
constexpr double turn=2.*std::numbers::pi;
constexpr double period=1./20000.;
double product(Triple a,Triple b) {return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
Triple add(Triple x,Triple y,double v) {
    for(int k=0;k<3;k++)x[k]+=v*y[k];
    return x;
}
struct Case {
    double initial,speed,w0,K,order,zero,pitch,Lq,Ld,R,origin,step,phase,skew;
    // 0 rest, 1 uniform, 2 reversal, 3 collision, 4 vibration
    int task,slots;
    std::vector<Triple> terms;
    struct Rate {Triple flux;double q,u,nm,power,heat,effort;};
    struct Sum {
        double q=0.,u=0.,torque=0.,net=0.,heat=0.,work=0.,peak=0.;
        void put(const Rate &r,double d) {
            q+=r.q*d;u+=r.u*d;torque+=r.nm*d;net+=r.power*d;heat+=r.heat*d;work+=r.effort*d;
        }
    };
    Rate evaluate(Triple state,double t,Triple voltage,double &peak) const {
        double x=initial,vel=speed;
        if(task==0)vel=0.;
        if(task==1)x+=t*vel;
        if(task==2) {
            x+=speed*std::sin(w0*t+phase)/w0;vel=speed*std::cos(w0*t+phase);
        }
        if(task==3) {
            double y=(t-.055)/.00075;
            x+=speed*(t-.425*.00075*(y+std::log(2.*std::cosh(y))));
            vel=speed*(.575-.425*std::tanh(y));
        }
        if(task==4) {
            x+=speed*(.10*t+.05*std::sin(w0*t+phase)/w0);
            vel=speed*(.1+.05*std::cos(w0*t+phase));
        }
        Triple q,r,coeff,amp;
        double angle=zero+x*order;
        for(int k=0;k<3;k++) {
            double a=angle-turn*k/3;
            q[k]=std::cos(a); r[k]=-std::sin(a);
            double b=a+pitch*std::sin(x+1.7);
            double h=std::cos(b);
            for(const auto &item:terms)h+=item[1]*std::cos(item[0]*b+item[2]);
            coeff[k]=h*K/1.5;
        }
        double Iq=product(q,state)/(1.5*Lq);
        double Iu=product(r,state)/(1.5*Ld);
        for(int l=0;l<3;l++) {
            amp[l]=q[l]*Iq+r[l]*Iu;
            peak=std::max(peak,std::abs(amp[l]));
        }
        // For fixed I, derivative of (Lq-Ld)/3 * (q dot I)^2.
        double torque=product(coeff,amp)+(Lq-Ld)*(2./3.)*product(q,amp)*product(r,amp)*order;
        Triple delta=add(add(voltage,coeff,-vel),amp,-R);
        double neutral=(delta[0]+delta[1]+delta[2])/3;
        for(double &e:delta)e-=neutral;
        return {delta,Iq,Iu*(order<0?-1:1),torque,product(amp,voltage),
                       product(amp,amp)*R,torque*vel};
    }
    void advance(Triple &s,Sum &y,Triple v,double start,double length) const {
        int steps=std::max(1,int(std::ceil(length/step)));
        double h=length/steps;
        for(int k=0;k<steps;k++) {
            double t=start+k*h;
            auto a=evaluate(s,t,v,y.peak);
            auto b=evaluate(add(s,a.flux,h/2),t+h/2,v,y.peak);
            auto c=evaluate(add(s,b.flux,h/2),t+h/2,v,y.peak);
            auto d=evaluate(add(s,c.flux,h),t+h,v,y.peak);
            y.put(a,h/6);y.put(b,h/3);y.put(c,h/3);y.put(d,h/6);
            for(int l=0;l<3;l++)s[l]+=h*(a.flux[l]+2*b.flux[l]+2*c.flux[l]+d.flux[l])/6;
        }
    }
    Sum integrate(int i,Triple &s,const double *pulse,double bus) const {
        double t0=origin+i*period;
        double cy=period/slots;
        double length=4200./slots;
        Sum y;
        for(int j=0;j<slots;j++) {
            Triple left,right;
            std::array<double,8> ticks{};
            ticks[7]=cy;
            for(int k=0;k<3;k++) {
                double duration=cy*pulse[3*j+k]/length+skew*(k==0?1:(k==1?-1:0));
                ticks[1+2*k]=left[k]=(cy-duration)*.5;
                ticks[2+2*k]=right[k]=(cy+duration)*.5;
            }
            std::sort(ticks.begin(),ticks.end());
            for(int n=1;n<8;n++) {
                double start=ticks[n-1],end=ticks[n],m=.5*(start+end);
                if(end-start<1.e-17)continue;
                Triple poles;
                for(int k=0;k<3;k++)poles[k]=(left[k]<m && m<right[k])?bus:0.;
                advance(s,y,poles,t0+j*cy+start,end-start);
            }
        }
        return y;
    }
};
}
extern "C" int replay(const double *x,int nterm,const double *pulse,int blocks,
                      const double *bus,double *result) {
    using namespace independent;
    if(nterm<0 || nterm>10 || blocks<=0 || blocks>4000 || x[11]<1.e-9 ||
       !(x[15]>=1 && x[15]<=5))return -1;
    Case a={x[0],x[1],x[2],x[3],x[4],x[5],x[6],x[7],x[8],x[9],x[10],x[11],
            x[12],x[13],int(x[14]),int(x[15]),{}};
    for(int k=0;k<nterm;k++)a.terms.push_back({x[16+3*k],x[17+3*k],x[18+3*k]});
    Triple flux{};
    for(int j=0;j<blocks;++j) {
        auto p=a.integrate(j,flux,pulse+j*a.slots*3,bus[j]);
        for(double value:{p.q,p.u,p.torque,p.net,p.heat,p.work})*result++=value/period;
        *result++=p.peak;
    }
    return 0;
}
