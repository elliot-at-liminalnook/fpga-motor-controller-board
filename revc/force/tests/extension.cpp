#include <algorithm>
#include <cmath>
#include <iostream>
#include "../extension.hpp"

int main() {
    int n;
    while (std::cin>>n) {
        if(n<2 || n>100000)return 1;
        Extension m;
        int first=-1;
        for(int i=0;i<n;i++) {
            double x,f,u;
            if(!(std::cin>>x>>f>>u))return 2;
            auto code=m.inspect(x,f,u);
            if(code && code!=(1u<<25))return 3;
            if(code && first<0)first=i;
        }
        std::cout<<first<<"\n";
    }
    return std::cin.eof()?0:4;
}
