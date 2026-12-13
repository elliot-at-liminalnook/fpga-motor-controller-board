#include "Vrange_h.h"
#include <cassert>
#include <cmath>
#include <iostream>
#include <cfenv>
int main(){
  Vrange_h dut;
  assert(std::fesetround(FE_TONEAREST)==0);
  unsigned usable=0;
  for(int quality=0;quality<2;++quality) for(int raw=-32768;raw<=32767;++raw){
    dut.sample_ok=quality;
    dut.raw=static_cast<unsigned short>(raw);
    dut.eval();
    double amps=raw*165.0/32768;
    int q=static_cast<int>(std::nearbyint(amps*32768/80));
    bool valid=quality && q>=-32768 && q<=32767;
    assert(bool(dut.outside_swing)==(std::abs(amps)>=150));
    assert(bool(dut.feedback_ok)==valid);
    assert(dut.feedback==static_cast<unsigned short>(valid?q:0));
    usable+=valid;
  }
  std::cout<<"PASS 131072 range vectors, "<<usable<<" usable codes\n";
}
