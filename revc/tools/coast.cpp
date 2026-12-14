#include "../plant/motor.hpp"
#include <iostream>
#include <string>
#include <iomanip>

using namespace drive;
int main() {
    std::string name;
    std::cout<<std::setprecision(15);
    while(std::cin>>name) {
        Motor motor;
        Spec& p=motor.p;
        int every,n;
        double dt,angle,cap,esr,volts,start,ceiling;
        if(!(std::cin>>dt>>n>>every>>p.gear>>p.Kt>>p.poles>>p.R>>p.L>>p.wire_R
             >>p.diode_R>>p.diode_V>>motor.joint.w>>angle>>motor.i[0]>>motor.i[1]
             >>motor.i[2]>>cap>>esr>>start>>ceiling)) return 2;
        p.shunt_R=0.;
        p.mode=Spec::DYNO;
        p.efficiency=1.;
        p.check();
        if(n<=0 || cap<=0 || esr<0. || std::abs(dot(motor.i,{1.,1.,1.}))>1.e-8) return 3;
        motor.joint.q=angle/(p.gear*p.poles);
        volts=start;
        double joule=motor.field(),max_v=start,max_i=0.,phase=maxabs(motor.i);
        double loss=0.,last=0.,worst=0.,max_i_time=0.,time_above=0.,time_at_peak=0.;
        int free=0;
        for(int k=0;k<n;k++) {
            auto prev=motor;
            double current=0.,terminal=0.,z=esr+dt*.5/cap;
            for(int it=0;it<24;it++) {
                motor=prev;
                terminal=volts+z*current;
                motor.step(0,terminal,0.,dt);
                double diff=std::abs(current+motor.dc_A);
                current=-motor.dc_A;
                if(diff<1e-10) break;
                if(it==23) throw std::logic_error("rail current convergence");
            }
            if(current< -1.e-7 || !std::isfinite(current+terminal)) return 4;
            if(every && k%every==0) {
                std::cout<<"T "<<name<<" "<<k*dt<<" "<<volts<<" "<<terminal<<" "<<current;
                for(double j:prev.i) std::cout<<" "<<j;
                std::cout<<" "<<prev.field()<<"\n";
            }
            loss+=current*current*esr*dt;
            volts+=current*dt/cap;
            if(current>max_i) { max_i=current; max_i_time=(k+.5)*dt; }
            if(current>.01) last=(k+1)*dt;
            if(terminal>ceiling) time_above+=dt;
            if(terminal>max_v) { max_v=terminal; time_at_peak=(k+.5)*dt; }
            phase=std::max(phase,maxabs(motor.i));
            double balance=.5*cap*(volts*volts-start*start)
                +loss+motor.field()-joule+motor.e.electric_losses()+motor.e.shaft+motor.e.floating;
            worst=std::max(worst,std::abs(balance));
            if(current<1.e-9 && maxabs(motor.i)<1e-9) ++free; else free=0;
            double line=2./root3*p.Kt*p.gear*std::abs(motor.joint.w);
            if(free>2 && volts>line) break;
        }
        std::cout<<"R "<<name<<" "<<volts<<" "<<max_v<<" "<<max_i<<" "<<phase
                 <<" "<<joule<<" "<<motor.field()<<" "<<motor.e.electric_losses()
                 <<" "<<loss<<" "<<motor.e.shaft<<" "<<motor.e.floating<<" "<<worst
                 <<" "<<last<<" "<<max_i_time<<" "<<time_at_peak<<" "<<time_above
                 <<" "<<motor.e.diode<<" "<<motor.e.copper()<<" "<<motor.kcl
                 <<" "<<.5*cap*(volts*volts-start*start)<<"\n";
    }
}
