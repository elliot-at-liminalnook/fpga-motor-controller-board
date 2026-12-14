#include "../plant/flux.hpp"
#include <iostream>
#include <iomanip>

using namespace drive;
#define require(expr) do {if(!(expr))throw std::logic_error(#expr);} while(false)
int main() {
    double radius_error=0.,quant=0.,closure=0.,differential=0.,energy=0.;
    unsigned worst=0,cases=0;
    Flux test;
    bool caught=false;
    try {test.set(0.,1.);} catch(const std::logic_error&) {caught=true;}
    require(caught);
    // Exact constant-voltage flux integral. A 48 V source, A commanded
    // high, two other legs low, no losses, gives 32 V in the alpha axis.
    // Reverse with B and C high. The flux must return to zero.
    constexpr double L=16.e-6;
    for(double floor:{1.,.75,.55,.25,.05}) for(double knee:{10.,30.,60.}) {
        double prior=0.;
        for(int factor:{1,2,4}) {
            double dt=1./(36.e6*factor),expected=0.,work=0.,error=0.;
            ChargeNetwork caps;
            Flux law;
            law.set(floor,knee);
            Flux::Vec i{};
            for(int n=0;n<2160*factor;n++) {
                bool forward=n<1080*factor;
                ChargeLeg legs[3];ChargeLeg::Point end[3];
                for(int j=0;j<3;j++) {
                    int state=((j==0)==forward)?1:-1;
                    legs[j]={2*L*i[j]/dt,2*L/dt,0.,48.,.8,1.,state};
                }
                double neutral=law.solve(caps,legs,end,i,dt,L);
                require(std::abs(neutral-(forward?16.:32.))<1.e-7);
                for(int j=0;j<3;j++) i[j]=2*end[j].M-i[j];
                double r=law.radius(i),z=r/knee;
                expected+=(forward?32.:-32.)*dt;
                double flux=L*(floor*r+(1.-floor)*knee*std::atan(z));
                quant=std::max(quant,std::abs(expected-flux));
                radius_error=std::max(radius_error,std::abs(r-i[0]));
                closure=std::max(closure,std::abs(i[0]+i[1]+i[2]));
                double h=1.e-4;
                double slope=(law.secant(r+h,L)*(r+h)-law.secant(r-h,L)*(r-h))/(2*h);
                if(r>h) differential=std::max(differential,std::abs(slope-law.radial(r,L))/L);
                work+=(forward?48.:-48.)*end[0].M*dt;
                error=std::max(error,std::abs(law.stored(i,L)-work));
                ++cases;
            }
            require(law.radius(i)<5.e-6);
            if(factor>1 && floor<1.) require(error<.27*prior);
            prior=error;
            if(factor==1) energy=std::max(energy,error);
            worst=std::max(worst,law.worst);
        }
    }
    require(quant<1.e-10 && closure<1.e-9 && radius_error<1.e-5 &&
            differential<1.e-8 && energy<1.e-5);
    std::cout<<std::setprecision(12)<<"{\"steps\":"<<cases<<",\"iterations\":"<<worst
       <<",\"peak_flux_error_Vs\":"<<quant<<",\"sum_A\":"<<closure
       <<",\"radius_error_A\":"<<radius_error<<",\"slope_relative\":"<<differential
       <<",\"energy_error_J\":"<<energy<<"}\n";
}
