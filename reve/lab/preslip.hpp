#pragma once
#include "../../revc/plant/effort.hpp"

// A second, restricted mechanical integrator. Use ONLY for the
// fixed-output case without lash. None of this state is observable.
namespace microslip {
using effort::need;
constexpr int N=3;
struct Parameters {
    double shape=0.;       // 0 historical, 1 elastic stops, 2 Dahl
    double spread=0.;      // normalized travel to the central stop
    double idle=0.;        // fraction of rated friction present at rest
    double moment=0.;      // reference load
    double speed=0.;       // additional damping
    double asym=0.;        // change with sign of the input
};
struct Segment {
    double end,mean,derivative;
};

// Integral along one chord, allowing one crossing to gross sliding.
// Dissipation includes lost energy if clamping pressure decreases.
inline Segment flow(double f,double k,double cap,double x,bool gradual){
    if(cap<=0. || k<=0.)return {};
    auto start=std::clamp(f,-cap,cap);
    if(x==0.)return {start,start,.5*k};
    double sign=std::copysign(cap,x);
    double end=start+k*x;
    if(!gradual) {
        if(std::abs(end)<=cap) return {end,start+.5*k*x,.5*k};
        double a=sign-start;
        double change=.5*a*a/(k*x);
        return {sign,sign-change,change/x};
    }
    // dF/dq = k (1 - F / signed_limit).
    double t=k*std::abs(x)/cap;
    if(t<.0001){
        double a=(sign-start);
        double av=start+a*t*(.5+t*(-1./6.+t*(1./24.-t/120.)));
        return {start+a*(-std::expm1(-t)),av,
                (a/sign)*k*(.5+t*(-1./3.+t*(.125-t/30.)))};
    }
    double change=(start-sign)*std::expm1(-t);
    double av=sign-change/t;
    return {start+change,av,(start+change-av)/x};
}

struct Bank {
    double state[N]{},elastic=0.,lost=0.,mean=0.,max_error=0.;
    double k[N]{};
    static constexpr double weights[N]={.20,.50,.30};
    static constexpr double travel[N]={.18,1.,6.};
    void setup(double strength,double stroke){
        need(strength>=0. && stroke>0.,"memory configuration");
        for(int i=0;i<N;i++)k[i]=strength*weights[i]/(stroke*travel[i]);
    }
    Segment advance(double bias,double H,double cap,bool gradual) {
        need(H>0. && cap>=0.,"solver monotonicity");
        double lo=(bias-cap)/H,hi=(bias+cap)/H;
        double distance=bias/H;
        // Each mean is non-decreasing in displacement. Bracket the
        // only root by the maximum absolute resisting moment.
        for(int iter=0;iter<64;++iter) {
            double sum=0.,slope=H;
            Segment cell[N];
            for(int i=0;i<N;i++){
                auto a=flow(state[i],k[i],cap*weights[i],distance,gradual);
                sum+=a.mean;
                slope+=a.derivative;
                cell[i]=a;
            }
            double residual=distance*H+sum-bias;
            if(std::abs(residual)<3.e-13*(1.+cap+std::abs(bias))) {
                mean=sum;
                double store=0.;
                for(int i=0;i<N;i++) {
                    state[i]=cell[i].end;
                    if(k[i]>0.)store+=.5*state[i]*state[i]/k[i];
                }
                double dissipation=mean*distance+elastic-store;
                need(dissipation>=-1.e-14,"passivity");
                lost+=dissipation;
                elastic=store;
                max_error=std::max(max_error,std::abs(residual));
                return {distance,sum,slope};
            }
            if(residual>0.)hi=distance;
            else lo=distance;
            double step=distance-residual/slope;
            distance=(step>lo && step<hi && iter<12)?step:.5*(lo+hi);
        }
        throw std::runtime_error("slip repair failed");
    }
};

struct Stand : public effort::Stand {
    Parameters p{};
    Bank bank{};
    void setup(const effort::Setting& description) {
        effort::Stand::setup(description);
        if(!p.shape)return;
        need((p.shape==1. || p.shape==2.) && p.spread>0. && p.idle>=0.
           && p.idle<=1. && p.moment>0. && p.speed>=0. && std::abs(p.asym)<1.
           && s.fixture==0. && s.play==0. && s.drag>=0.,"restricted plant");
        bank.setup(servo::mesh_loss(p.moment,p.moment,s.efficiency)+s.drag,
                   p.spread*p.moment/body.link.K);
    }
    void step(double torque,double external,double dt) {
        if(!p.shape) {effort::Stand::step(torque,external,dt);return;}
        need(external==0. && body.output.q==0. && body.output.w==0.,"unrestrained");
        auto& m=body.rotor;
        double K=body.link.K,C=body.link.C;
        double cap=(1.-p.idle)*servo::mesh_loss(torque,link(),s.efficiency)
                       +p.idle*servo::mesh_loss(p.moment,p.moment,s.efficiency)+s.drag;
        cap*=torque>=0. ? 1.+p.asym : 1.-p.asym;
        double bias=2.*body.Jr*m.w/dt+torque-K*m.q;
        double total=2.*body.Jr/(dt*dt)+.5*K+(C+p.speed)/dt;
        double distance=bank.advance(bias,total,cap,p.shape==2.).end;
        double speed=distance/dt;
        body.drive+=torque*distance;
        body.resistance+=p.speed*distance*speed;
        body.transmission+=C*distance*speed;
        m.q+=distance;
        m.w=2.*speed-m.w;
        mech_error=body.error(0.)+bank.elastic+bank.lost;
    }
};
} // namespace microslip
