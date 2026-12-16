// Execute the actual veto against independently generated readings.
// The separate Python calculation derives its answer from whole traces.
#include <cmath>
#include <iostream>
#include "../surface_watch.hpp"

int main() {
    int n;
    while(std::cin>>n) {
        if(n<=0 || n>50000)return 1;
        SurfaceWatch probe;
        int first=-1;
        unsigned code=0;
        for(int i=0;i<n;i++) {
            double x,y,t;
            if(!(std::cin>>x>>y>>t))return 2;
            unsigned observed=probe.inspect(x,y,t);
            if(observed && first<0){first=i;code=observed;}
        }
        std::cout<<first<<" "<<code<<"\n";
    }
    return std::cin.eof()?0:3;
}
