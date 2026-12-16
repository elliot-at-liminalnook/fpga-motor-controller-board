// Drive the exact monitor with recorded digital inputs. Keep raw terminal
// voltage separate so Python can replay its own converter and regression.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
#include "../coil_motion.hpp"

int main() {
    int n;
    std::cout<<std::setprecision(16);
    while(std::cin>>n){
        CoilMotion sensor{};
        double voltage=0.;
        int first=-1;
        for(int i=0;i<n;++i){
            double wire,delivered,position,demand,volts;
            if(!(std::cin>>wire>>delivered>>position>>demand>>volts))return 2;
            unsigned flag=sensor.check(i,voltage,wire,delivered,position,demand);
            if(flag && first<0)first=i;
            voltage=volts;
        }
        std::cout<<first<<" "<<sensor.lag<<" "<<sensor.ready;
        for(auto x:sensor.gain)std::cout<<" "<<x;
        std::cout<<"\n";
    }
}
