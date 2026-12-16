#pragma once
#include "direction.hpp"

namespace stylus {
// Simulated light path blocked as the disk moves toward the carrier.
// Its only mechanical input is relative motion of the two vane mounts.
// A comparator can withdraw drive authority without knowing a setpoint.
struct Sensor {
    double centre=0.,scale=0.,rise=0.,fall=0.,gain=0.,leak=0.,beta=0.,rc=0.;
    double fast=1.,slow=1.,elapsed=0.;
    int enabled=1,failed=-1,broken=0,delay=0,due=-1;
    bool first=true;
    void read(std::istream& in) {
        if(!(in>>centre>>scale>>rise>>fall>>gain>>leak>>beta>>rc>>enabled>>failed>>broken>>delay)
           || !(centre>=.00005 && centre<=.00095 && (enabled==0 || enabled==1) && scale>0. && scale<=.0002 &&
             rise>0. && fall>0. && gain>=0. && gain<=3. && leak>=0. && leak<=2. &&
             beta>=0. && beta<=1. && rc>0. && failed>=-1 && broken>=0 && broken<=2 &&
             delay>=0 && delay<=40))
            throw std::invalid_argument("optical channel");
    }
    // Approximate horizontal transmission and separate electrical time constants.
    // The flag is present before startup. Saturating bright and broken wire
    // faults exercise opposite directions of the comparator.
    void step(double deflection,int j,double dt) {
        elapsed+=dt;
        if(elapsed<5.e-6)return;
        double r=elapsed;
        elapsed=0.;
        if(!enabled || due>=0)return; // explicit disabled comparison
        double light=leak+gain*(.04+.92/(1.+std::exp(cap((deflection-centre)/scale,32.))));
        if(failed>=0 && j>=failed) {
            if(broken==1)light=0.;
            if(broken==2)light=1.;
        }
        if(first) {
            first=false;
            slow=fast=light;
        }
        double rate=light>fast?rise:fall;
        fast+=-std::expm1(-2.1972245773362196*r/rate)*(light-fast);
        slow+=-std::expm1(-r/rc)*(fast-slow);
        if(fast<.5 || (beta>0. && slow-fast>beta))due=j+1+delay;
    }
    bool veto(int j)const{return due>=0 && j>=due;}
};
} // namespace stylus
