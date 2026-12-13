// Two closed loops on actual RTL. Balanced star windings, locked shaft, no back EMF.
// Gates released during dead time freewheel to the rail given by current polarity.
// Mode 2 solves the ideal diode complementarity condition with a floating star.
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
double theta=0;
double iq(int a){return (phase[a][1]-phase[a][2])/sqrt(3.0)*cos(theta)-phase[a][0]*sin(theta);}
#ifdef INTERSAMPLE
struct Window {
  unsigned count=0;
  double sum=0, squares=0, maximum=0, phase_peak=0;
  void observe(int a){
    double q=iq(a);
    ++count;sum+=q;squares+=q*q;
    maximum=std::max(maximum,std::abs(q));
    for(double x:phase[a])phase_peak=std::max(phase_peak,std::abs(x));
  }
};
Window cycle_stats[2];
bool capture=false;
#ifdef FIRST_CYCLES
// Index 0 starts immediately after the first sample strobe that accepts
// this setpoint. The prior command still influences the first PWM cycle.
Window early[2][40];
int period=-1;
#endif
#endif
void tick(){
  m.clk=0;m.eval();m.clk=1;m.eval();
  for(int i=0;i<2;i++){
    double u[3]{},mean=0;
    bool off[3]{}; int active=0;
    for(int k=0;k<3;k++){
      int b=1<<(k+6*i);
      bool hi=m.gates&(b<<3),lo=m.gates&b;
      assert(!(hi&&lo));
      if(hi||lo)active++;else off[k]=true;
      u[k]=hi?bus:lo?0:(blank==1||std::abs(phase[i][k])<1.e-8?bus/2:phase[i][k]>0?0:bus);
      mean+=u[k]/3;
    }
    if(blank==2 && active<3) {
      // Exact RL update for each held terminal. A disconnected phase either
      // ends with zero current, or conducts in the appropriate diode direction.
      double low=0,high=bus;
      for(int it=0;it<40;it++){
        mean=(low+high)*.5;
        double diff=0;
        for(int k=0;k<3;k++){
          if(off[k])u[k]=std::clamp(mean-(1-alpha)*phase[i][k]*res/alpha,0.,bus);
          diff+=u[k]-mean;
        }
        if(diff>0)low=mean;else high=mean;
      }
    }
    for(int k=0;k<3;k++){
      phase[i][k]+=alpha*((u[k]-mean)/res-phase[i][k]);
      assert(std::isfinite(phase[i][k]));
    }
#ifdef INTERSAMPLE
    if(capture)cycle_stats[i].observe(i);
#ifdef FIRST_CYCLES
    if(period>=0 && period<40)early[i][period].observe(i);
#endif
#endif
    assert(std::abs(phase[i][0]+phase[i][1]+phase[i][2])<1e-8);
  }
}
int encode(double x){
  return int(std::round(std::clamp(x/span,-1.,32767./32768)*32768.))&65535;
}
void frame(double request){
  int data[10];
  for(int a=0;a<2;a++){
    for(int k=0;k<3;k++){
#ifdef WIDE_TEST
      data[5*a+k]=int(std::nearbyint(std::clamp(phase[a][k]/165.,-1.,32767./32768)*32768.))&65535;
#else
      data[5*a+k]=encode(phase[a][k]);
#endif
    }
    data[5*a+3]=int(std::round(theta*65536/(2*M_PI)))&65535;
    data[5*a+4]=encode(a?-request:request);
  }
  m.write=1;
  for(int j=0;j<10;j++){
    m.data=data[j];m.address=j;tick();
  }
  m.write=0;m.commit=1;tick();m.commit=0;tick();
}
int main(int argc,char **argv){
#ifdef RTL_CHECK
  assert(argc==6);
  theta=std::atof(argv[4])*M_PI/6;
#elif defined(REVB_STUDY)
  assert(argc==5 || argc==6);
  m.trial_ff=std::atoi(argv[3]);
  theta=std::atof(argv[4])*M_PI/6;
  if(std::atoi(argv[3])==-1){
    double ripple=sin(3*theta);
    m.trial_ff=std::atoi(argv[1])?1051:int(std::round(900+151*ripple*ripple));
  }
#else
  assert(argc==3);
#endif
  bool heavy=std::atoi(argv[1]);blank=std::atoi(argv[2]);
  bus=heavy?48:24;res=heavy?.039:.35;ind=heavy?16e-6:.0009;span=heavy?80:8;
#if defined(REVB_STUDY) || defined(RTL_CHECK)
  if(argc==6)ind*=std::atof(argv[5]);
#endif
#ifdef MOTOR_SENSITIVITY
  assert(heavy && argc==6 && std::getenv("REVB_TEST_BUS"));
  bus=std::atof(std::getenv("REVB_TEST_BUS"));
  assert(bus>=24 && bus<=50.4);
#endif
#ifdef GAIN_TEST
  const int p=std::lround(1285.*std::atof(argv[5])*48./bus);
  const int i=std::lround(1333.*48./bus);
  assert(p>0 && p<=32767 && i>0 && i<=32767);
  m.trial_p=p;m.trial_i=i;
#endif
  alpha=-std::expm1(-res/ind/36e6);
  m.safety_ok=1;m.stop_contact=3;m.permit=0;m.lease_ok=m.feedback_ok=3;m.rst=1;tick();tick();m.rst=0;tick();
  m.stop_contact=0;m.permit=1;for(int j=0;j<30;j++)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(m.live==3);
  frame(0);
  while(!m.sample)tick();
  double tiny=heavy?.05:.005;
#if defined(REVB_STUDY) || defined(RTL_CHECK)
  for(double ref:{tiny,-tiny,0.}){
    int skip=40,stop=200;
#else
  for(double ref:{0.,1.,-1.,0.,tiny,-tiny}){
    int skip=std::abs(ref)<0.1 && ref!=0 ? 8000:600,stop=skip+2000;
#endif
    double sum[2]={},ss[2]={},peak[2]={};
    int samples=0;
#ifdef INTERSAMPLE
    cycle_stats[0]=cycle_stats[1]=Window{};
#endif
    for(int j=0;j<stop;j++){
#ifdef INTERSAMPLE
      capture=j>=skip;
#ifdef FIRST_CYCLES
      if(!j)for(auto &axis:early)for(auto &w:axis)w=Window{};
      period=j-1;
#endif
#endif
      // Submit the next set 24 clocks ahead of the sample epoch.
      for(int k=0;k<1776;k++)tick();
      frame(ref);
      for(int k=0;k<12;k++)tick();
      assert(m.live==3 && m.sample && !m.fault);
      if(j>=skip){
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
#if defined(REVB_STUDY) || defined(RTL_CHECK)
#ifdef MOTOR_SENSITIVITY
      std::cout<<bus<<",";
#endif
      if(argc==6)std::cout<<argv[5]<<",";
      std::cout<<argv[3]<<","<<argv[4]<<",";
#endif
      std::cout<<(heavy?"H":"P")<<","<<blank<<","<<a<<","<<(a?-ref:ref)<<","<<mean<<","<<sd<<","<<peak[a];
#ifdef INTERSAMPLE
      const auto &w=cycle_stats[a];
      assert(w.count==1800u*samples && w.maximum>=peak[a]);
      std::cout<<","<<w.sum/w.count<<","<<std::sqrt(w.squares/w.count)<<","<<w.maximum<<","<<w.phase_peak;
#endif
#ifdef FIRST_CYCLES
      double peak_early=0, largest_mean=0, first=.0, second=.0;
      unsigned peak_cycle=0;
      for(unsigned k=0;k<40;k++){
        auto &u=early[a][k];
        assert(u.count==1800);
        if(u.maximum>peak_early){peak_cycle=k+1;peak_early=u.maximum;}
        largest_mean=std::max(largest_mean,std::abs(u.sum/u.count));
        (k<20?first:second)+=u.sum/u.count/20;
      }
      std::cout<<","<<peak_early<<","<<peak_cycle<<","<<largest_mean<<","<<first<<","<<second;
#endif
      std::cout<<"\n";
    }
  }
}
