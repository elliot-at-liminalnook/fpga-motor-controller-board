// Independent balanced sine inputs. Test the actual clocked arithmetic.
#include "Vfoc_core2.h"
#include <cmath>
#include <iostream>
#include <iomanip>
#include <algorithm>
#include <stdexcept>
double tau=2.*std::acos(-1.);
int word(double i) {return std::lround(i*32768./80.);}
double physical(int16_t w) {return w*80./32768.;}
int main(){
    Vfoc_core2 d;
    auto tick=[&](){ d.clk=0; d.eval(); d.clk=1; d.eval(); };
    d.rst=1; d.start=0; d.hold=1;
    d.ia=d.ib=d.ic=d.angle=d.angle_out=d.id_ref=d.iq_ref=d.kp=d.ki=0;
    d.open=0; d.ff=d.vd_set=0;
    for(int k=0;k<5;k++) tick();
    d.rst=0;
    for(int k=0;k<40;k++) tick();
    if(!d.mul_checked || d.mul_bad) throw std::logic_error("arithmetic not ready");
    std::cout<<std::setprecision(11);
    for(double i:{.05,30.,46.,47.,55.,60.,70.,79.}){
        double worst_q=0.,worst_d=0.,high=0.,low=1.e10,first=0.;
        int n=0,bad=0,ticks=0;
        for(int sign:{-1,1}) for(int k=0;k<1024;k++){
            double q=i*sign;
            double t=tau*k/1024.;
            d.angle=d.angle_out=k*64;
            d.ia=word(-q*std::sin(t));
            d.ib=word(-q*std::sin(t-tau/3));
            d.ic=word(-q*std::sin(t+tau/3));
            d.iq_ref=word(q);
            d.start=1; tick(); d.start=0;
            int j=0;
            while(!d.done && j<69){tick();j++;}
            if(!d.done || d.mul_bad || j!=66) throw std::logic_error("timing");
            ticks=j;
            double actual=sign*physical(d.iq);
            if(!k && sign==1) first=actual;
            low=std::min(low,actual); high=std::max(high,actual);
            worst_d=std::max(worst_d,std::abs(physical(d.id)));
            worst_q=std::max(worst_q,std::abs(actual-i));
            if(std::abs(actual-i)>.015 || std::abs(physical(d.id))>.015) bad++;
            n++;
        }
        std::cout<<i<<" "<<n<<" "<<bad<<" "<<low<<" "<<high<<" "<<first<<" "<<worst_q
            <<" "<<worst_d<<" "<<ticks<<"\n";
    }
    d.final();
}
