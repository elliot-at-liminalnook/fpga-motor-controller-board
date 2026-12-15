#include "../plant/progress.hpp"
#include <cmath>
#include <iostream>
#include <stdexcept>
static void require(bool a){
    if(!a)throw std::logic_error("progress");
}
int main() {
    int cases=0;
    for(unsigned start:{0u,2u,0x7ffeu,0xfffcu,0xffffu}) {
        for(int step=-21;step<=21;++step) {
            unsigned angle=(start+step)&65535u;
            require(Progress::distance(angle,start)==step);
            for(unsigned percent:{25u,70u})for(int amount:{0,100,250,450,800}) {
                Progress detector;
                detector.percent=percent;
                const double target=amount*1.e-3;
                for(int j=0;j<8;++j)
                    require(!detector.blocked(start,start,.004,0.));
                bool result=detector.blocked(angle,start,.004+target/400.,0.);
                require(result==(amount>=300 && step*Progress::rad*400.<=target*percent*.01));
                ++cases;
            }
        }
    }
    Progress held;
    for(unsigned j=0;j<1500;++j)require(!held.blocked(j,j,.02,.01));
    for(int j=0;j<50;++j)require(!held.blocked(1500,1500,.02-.0001*j,.01));
    std::cout<<cases<<" counter histories and static holds\n";
}
