#pragma once
// Midpoint integration with time-resolved supply, winding, shaft and
// magnetic work. The motion comes from the independent imposed trajectory.
// A star carries no triplen line current. Evaluate phases before projection.
#include "coil.hpp"
#include "transducer.hpp"

namespace rotation {
using namespace switched;
constexpr double tick=1./20000.;
constexpr int lattice=12;
struct Point {
    double speed,x,y,A,B; // rad/s, rotor cos and sin, physical back V/(rad/s)
    Point plus(Point z,double f) const {
        return {speed+f*z.speed,x+f*z.x,y+f*z.y,A+f*z.A,B+f*z.B};
    }
    static Point mix(Point h,Point p,Point m,Point q,double u) {
        // Lagrange basis at -1,0,1,2. Normalize the angular vector only.
        Point a={};
        a=a.plus(m,-u*(u-1)*(u-2)/6);
        a=a.plus(h,(u+1)*(u-1)*(u-2)*.5);
        a=a.plus(p,-(u+1)*u*(u-2)*.5);
        a=a.plus(q,(u+1)*u*(u-1)/6);
        double d=1./std::sqrt(a.x*a.x+a.y*a.y);
        a.x*=d;a.y*=d;
        return a;
    }
};
inline Point at(const Point *z,double time) {
    // First element precedes the carrier block by one lattice interval.
    double u=std::clamp(time*lattice/tick,0.,double(lattice));
    auto n=std::min(int(u),lattice-1);
    return Point::mix(z[n+1],z[n+2],z[n],z[n+3],u-n);
}

struct Interval {
    double time=0.,net=0.,dissipation=0.,shaft=0.,storage=0.;
    double Nm_s=0.,peak_A=0.,peak_Nm=0.,square_sum=0.,abs_v=0.;
    C average={},flux={};
    double residual() const {return net-dissipation-shaft-storage;}
};
struct Winding {
    double R,Lq,Lu;
    int pair;                // signed by phase order
    C state{};               // rotating q,u amperes
    double field() const {
        return .75*(Lq*state.real()*state.real()+Lu*state.imag()*state.imag());
    }
    Phases currents(Point f) const {return phase(state*C(f.x,f.y));}
    void step(double dt,Point f,const Phases &poles,Interval &y) {
        // L i' + R i + w J L i = v - k*Omega
        // Implicit midpoint solves for the midpoint current, no
        // forward-Euler stability limit and exact quadratic energy identity.
        double half=dt*.5;
        double w=f.speed*pair;
        C axis(f.x,f.y),volt=space(poles)*std::conj(axis);
        C gradient=C(f.A,f.B)*std::conj(axis);
        C force=volt-f.speed*gradient;
        double aa=Lq+R*half,bb=-w*Lu*half;
        double ca=w*Lq*half,dd=Lu+R*half;
        double inv=1./(aa*dd-bb*ca);
        double U=Lq*state.real()+half*force.real();
        double V=Lu*state.imag()+half*force.imag();
        double iq=(dd*U-bb*V)*inv,iu=(aa*V-ca*U)*inv;
        C i(iq,iu);
        double joule=1.5*std::norm(i);
        double coupling=1.5*double(pair)*(Lq-Lu)*iq*iu;
        double nm=1.5*dot(gradient,i)+coupling;
        double energy=field();
        state=2.*i-state;
        y.time+=dt;
        y.net+=1.5*dt*dot(volt,i);
        y.dissipation+=dt*R*joule;
        y.shaft+=dt*nm*f.speed;
        y.storage+=field()-energy;
        y.Nm_s+=dt*nm;
        y.square_sum+=dt*joule;
        y.peak_A=std::max(y.peak_A,top(axis*i));
        y.peak_Nm=std::max(y.peak_Nm,std::abs(nm));
        y.average+=dt*i;
        y.flux+=dt*f.speed*gradient;
    }
};

struct Edge {double at;int leg;bool high;};
inline void ordered(Edge (&x)[6]) {
    for(int a=1;a<6;a++) {
        Edge e=x[a];
        int h=a;
        while(h>0 && e.at<x[h-1].at) {x[h]=x[h-1];h--;}
        x[h]=e;
    }
}

struct Electronics {
    double vdc,gap,diode,skew;
    int carriers,samples,refinement;
    field::Filter amp;
    Converter adc;
    Winding motor;
    // Physical leg width and rail, never an ideal desired voltage.
    template<class OnSample> Interval block(const Point *ref,const unsigned (*counts)[3],
                                unsigned half,OnSample read) {
        double period=tick/carriers;
        double next_sample=tick*.5/samples;
        int idx=0;
        Phases poles{};
        Interval y;
        double now=0.;
        Point start=at(ref,now);
        auto current=motor.currents(start);
        auto advance=[&](double end) {
            while(now<end-1.e-15) {
                double when=std::min(next_sample,end);
                bool sampled=next_sample<=end+1.e-15;
                if(sampled) {
                    next_sample=(idx+1.5)*tick/samples;
                    if(idx+1==samples)next_sample=tick*2.;
                }
                double dt=(when-now)/refinement;
                for(int n=0;n<refinement;n++) {
                    Point center=at(ref,now+.5*dt);
                    motor.step(dt,center,poles,y);
                    now+=dt;
                    auto later=motor.currents(at(ref,now));
                    if(dt>1.e-15 && amp.first>0)amp.step(current,later,dt);
                    current=later;
                    y.peak_A=std::max(y.peak_A,std::max({std::abs(current[0]),
                                 std::abs(current[1]),std::abs(current[2])}));
                }
                now=when;
                if(sampled) {
                    read(idx,adc,amp.first>0?amp.y:current,poles);
                    idx++;
                }
            }
            now=end;
        };
        for(int k=0;k<carriers;k++) {
            Edge edges[6];
            for(int h=0;h<3;h++) {
                double width=.5*period*counts[k][h]/half;
                // Independent pulse-width mismatch on the U and V legs.
                if(h==0)width+=skew*.5;
                if(h==1)width-=skew*.5;
                need(width>gap && width<.5*period-gap,"edge room");
                double center=period*(k+.5);
                edges[h]={center-width,h,true};
                edges[3+h]={center+width,h,false};
            }
            ordered(edges);
            if(!gap) {
                for(auto &e:edges) {
                    advance(e.at);
                    poles[e.leg]=e.high?vdc:0.;
                }
            } else {
                // Fixed break-before-make. Approximate immediate diode
                // clamping with sign at opening. No Coss, no reverse recovery.
                int pos=0,on=0;
                while(on<6) {
                    if(pos<6 && edges[pos].at<edges[on].at+gap) {
                        Edge e=edges[pos++];
                        advance(e.at);
                        poles[e.leg]=current[e.leg]<0. ? vdc+diode:-diode;
                    } else {
                        Edge e=edges[on++];
                        advance(e.at+gap);
                        poles[e.leg]=e.high?vdc:0.;
                    }
                }
            }
        }
        advance(tick);
        need(idx==samples && std::abs(y.time-tick)<1.e-12,"sample schedule");
        return y;
    }
};
} // namespace rotation
