// Two closed loops on actual RTL. Balanced star windings, locked shaft, no back EMF.
// Gates released during dead time freewheel to the rail given by current polarity.
// The zero-current floating terminal is approximated by half the bus.
#include "Vpair.h"
#include <cmath>
#include <cassert>
#include <algorithm>
#include <iostream>
#include <array>
#include <cstdlib>
Vpair m;
double phase[2][3]{},bus,res,ind,span,alpha;
int blank=0;
double iq(int a){return (phase[a][1]-phase[a][2])/sqrt(3.0);}
void tick(){
  m.clk=0;m.eval();m.clk=1;m.eval();
  for(int i=0;i<2;i++){
    double u[3]{},mean=0;
    int active=0;
    for(int k=0;k<3;k++){
      int b=1<<(k+6*i);
      bool hi=m.gates&(b<<3),lo=m.gates&b;
      assert(!(hi&&lo));
      if(hi||lo)active++;
      u[k]=hi?bus:lo?0:(blank||std::abs(phase[i][k])<1.e-8?bus/2:phase[i][k]>0?0:bus);
      mean+=u[k]/3;
    }
    for(int k=0;k<3;k++){
      phase[i][k]+=alpha*((u[k]-mean)/res-phase[i][k]);
      assert(std::isfinite(phase[i][k]));
    }
    assert(std::abs(phase[i][0]+phase[i][1]+phase[i][2])<1e-8);
  }
}
int encode(double x){
  return int(std::round(std::clamp(x/span,-1.,32767./32768)*32768.))&65535;
}
void frame(double request){
  int data[10];
  for(int a=0;a<2;a++){
    for(int k=0;k<3;k++)data[5*a+k]=encode(phase[a][k]);
    data[5*a+3]=0;
    data[5*a+4]=encode(a?-request:request);
  }
  m.write=1;
  for(int j=0;j<10;j++){
    m.data=data[j];m.address=j;tick();
  }
  m.write=0;m.commit=1;tick();m.commit=0;tick();
}
int main(int argc,char **argv){
  assert(argc==3);
  bool heavy=std::atoi(argv[1]);blank=std::atoi(argv[2]);
  bus=heavy?48:24;res=heavy?.039:.35;ind=heavy?16e-6:.0009;span=heavy?80:8;
  alpha=-std::expm1(-res/ind/36e6);
  m.lease_ok=m.feedback_ok=3;m.rst=1;tick();tick();m.rst=0;tick();
  m.permit=1;for(int j=0;j<30;j++)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(m.live==3);
  frame(0);
  while(!m.sample)tick();
  double tiny=heavy?.05:.005;
  for(double ref:{0.,1.,-1.,0.,tiny,-tiny}){
    double sum[2]={},ss[2]={},peak[2]={};
    int samples=0;
    for(int j=0;j<160;j++){
      // Submit the next set 24 clocks ahead of the sample epoch.
      for(int k=0;k<1776;k++)tick();
      frame(ref);
      for(int k=0;k<12;k++)tick();
      assert(m.live==3 && m.sample && !m.fault);
      if(j>=60){
        samples++;
        for(int a=0;a<2;a++){
          double x=iq(a);
          sum[a]+=x;ss[a]+=x*x;peak[a]=std::max(peak[a],std::abs(x));
        }
      }
    }
    for(int a=0;a<2;a++){
      double mean=sum[a]/samples;
      double sd=std::sqrt(std::max(0.,ss[a]/samples-mean*mean));
      std::cout<<(heavy?"H":"P")<<","<<blank<<","<<a<<","<<(a?-ref:ref)<<","<<mean<<","<<sd<<","<<peak[a]<<"\n";
    }
  }
}
