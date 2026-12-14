#include "../plant/servo.hpp"
#include "../plant/link.hpp"
#include <iostream>
#include <iomanip>
#include <cmath>

#define verify(expr) do {if(!(expr)) throw std::logic_error(#expr);} while(false)
int main() {
    using namespace servo;
    Controller c;
    c.gains.check();
    for(int i=-32767;i<=32767;i++) {
        for(int anchor:{0,1,4096,32768,65535})
            verify(c.delta(uint16_t(i+anchor),anchor)==i);
    }
    // Repeated wrap, both directions. One count per update.
    double vel=0.;
    for(int sign:{-1,1}) {
        c=Controller{};
        for(int step=1;step<=200000;step++) {
            c.update(uint16_t(sign*step),{});
            verify(c.count==sign*step);
        }
        vel=std::max(vel,std::abs(c.w-sign*quantum/interval));
        verify(c.saturated && c.amps==-sign*c.gains.limit);
    }
    verify(vel<1.e-12);
    double worst=0.;
    for(double d:{-.3,.03,.1}) {
        for(double T:{.01,.068,.350}) {
            auto start=move(0.,T,d),end=move(T,T,d);
            verify(start.q==0. && end.q==d && start.w==0. && end.w==0. && start.a==0. && end.a==0.);
            // The maximum acceleration occurs at (3-sqrt(3))/6.
            double a=move(T*(3.-std::sqrt(3.))/6.,T,d).a;
            verify(std::abs(a*T*T/d-10./std::sqrt(3.))<1.e-13);
            // Integrate the derivative and compare to the endpoints.
            double s=0.;
            for(int i=0;i<4096;i++) s+=move((i+.5)*T/4096,T,d).w*T/4096;
            worst=std::max(worst,std::abs(s-d));
        }
    }
    verify(worst<1.e-12);
    double ferr=0.;
    for(double eta:{.5,.7,.9,1.}) for(double t:{.01,5.,32.}) {
        double forward=eta*t,reverse=t/eta;
        ferr=std::max({ferr,std::abs(t-mesh_loss(t,-forward,eta)-forward),
                       std::abs(t+mesh_loss(t,-reverse,eta)-reverse)});
    }
    verify(ferr<1.e-12);
    // A released rotor coupled to a stationary output by a linear spring.
    // Independent closed form uses conservation of momentum and the
    // relative oscillator. Friction, gravity, backlash and damping absent.
    double qerr=0.,werr=0.,energy=0.,fine=0.;
    for(int factor:{1,2})
    for(double J:{.0005,.05,.2}) {
        suspension::Device p;
        p.gravity=0.;p.Jr=.1*J;p.Jo=.9*J;p.link.C=0.;
        double w=tau*175.;
        p.link.K=w*w*p.Jr*p.Jo/J;
        p.stationary(0.,0.);
        p.rotor.w=1.;
        double init=p.stored();
        for(int i=1;i<=60000*factor;i++) {
            double dt=1./36000000./factor,t=i*dt;
            p.advance(dt,0.,0.,0.,0.);
            double v=.1*(1.-std::cos(w*t)),pos=.1*(t-std::sin(w*t)/w);
            qerr=std::max(qerr,std::abs(p.output.q-pos));
            werr=std::max(werr,std::abs(p.output.w-v));
            auto& value=factor==1?energy:fine;
            value=std::max(value,std::abs(p.error(init))/init);
        }
    }
    // At the turning point the predicted midpoint position contributes
    // 0.9*(omega*dt)^2/8 relative energy error to leading order. Check
    // both that bound and second-order convergence on the finer grid.
    double term=.9*std::pow(tau*175./36000000.,2)/8.;
    verify(qerr<1.e-12 && werr<1.e-9 && std::abs(energy-term)<2.e-12);
    verify(fine<1.e-10 && std::abs(energy/fine-4.)<.06);
    Wall wall{.04,150.,.03};
    double passive=0.;
    for(int x=-80;x<=80;x++) for(int w=-50;w<=50;w++) {
        double q=x/1000.;
        double m=wall.moment(q,w);
        verify(m>=0. && (q>wall.start || m==0.));
        double conservative=wall.k*std::max(0.,q-wall.start);
        passive=std::min(passive,(m-conservative)*w);
    }
    verify(passive>=0.);
    std::cout<<std::setprecision(12)<<"{\"wraps\":327675,\"speed_error_rad_s\":"<<vel
      <<",\"travel_error_rad\":"<<worst<<",\"friction_error_Nm\":"<<ferr
      <<",\"spring_position_error_rad\":"<<qerr<<",\"spring_speed_error_rad_s\":"<<werr
      <<",\"spring_relative_energy_error\":"<<energy<<",\"refined_error\":"<<fine<<",\"wall_min_loss_W\":"<<passive<<"}\n";
}
