#include "Vprojected.h"
#include <cassert>
#include <cmath>
#include <algorithm>
#include <iostream>
#include <cstdint>
int main(){
  Vprojected dut;
  // Independently derive the overlap threshold from the three phase voltages.
  // Exhaust the angle words, both polarities, the two tapers and saturation.
  double worst=0;
  for(int a=0;a<65536;++a){
    dut.angle=a;
    double t=(a>>6)*(2*M_PI/1024);
    double spread=std::max({sin(t),sin(t+2*M_PI/3),sin(t-2*M_PI/3)})-
                  std::min({sin(t),sin(t+2*M_PI/3),sin(t-2*M_PI/3)});
    double ideal=25.*32768/(519*spread);
    dut.request=20;dut.eval();
    int code=int16_t(dut.bias);
    double error=std::abs(code-ideal-OFFSET_TEST);
    worst=std::max(worst,error);
    assert(error<3);
    auto check=[&](int q){
      dut.request=q;dut.eval();
      int weight=std::clamp(std::min(std::abs(q),48-std::abs(q)),0,16);
      assert(int16_t(dut.bias)==(q<0?-1:1)*(weight*code/16));
    };
    for(int q=-48;q<=48;q++)check(q);
    check(-32768);check(32767);
  }
  std::cout<<"PASS projected angle and request limits, worst code error "<<worst<<"\n";
}
