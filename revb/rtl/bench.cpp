#include "Vpair.h"
#include <cassert>
#include <iostream>
Vpair m;
int age[12]={};
unsigned driven=0;
void tick(){
  m.clk=0;m.eval();m.clk=1;m.eval();
  for(int a=0;a<12;++a){
    int other=a%6<3?a+3:a-3;
    if(m.gates&(1<<a)){
      assert(!(m.gates&(1<<other)) && age[other]>=24);
      age[a]=0;driven|=1<<a;
    }else age[a]++;
  }
}
void proof(){
  m.permit=0;m.stop_contact=3;tick();m.stop_contact=1;tick();
  m.stop_contact=0;tick();m.permit=1;
}
void startup(){
  proof();
  for(int j=0;j<25;++j)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(m.live==3);
}
void load(bool saturated=false){
  m.write=1;
  for(int j=0;j<10;j++){
    m.address=j;
    m.data=j==4?(saturated?32767:256):(j==9?(saturated?32768:65280):0);tick();
  }
  m.write=0;m.commit=1;tick();m.commit=0;tick();
}
int main(){
  m.safety_ok=1;m.stop_contact=0;m.lease_ok=m.feedback_ok=3;m.rst=1;tick();tick();m.rst=0;
  m.permit=1;m.arm=1;tick();m.arm=0;tick();assert(m.live==0);
  // Losing permission alone cannot stand in for a stop-contact test.
  m.permit=0;tick();m.permit=1;
  for(int j=0;j<25;j++)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(m.live==0);
  for(int pins:{1,2,3}){
    m.permit=0;m.stop_contact=pins;tick();
    if(pins==3){ m.safety_ok=0;tick(); }
    m.stop_contact=0;m.safety_ok=1;m.permit=1;
    for(int j=0;j<25;j++)tick();
    m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
    assert(!m.live);
  }
  // A second inhibition without a stop cannot reuse the first proof.
  proof();tick();m.permit=0;tick();m.permit=1;
  for(int j=0;j<25;++j)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(!m.live);
  // Nor can a stop with permit stuck on count as a successful inhibition.
  m.stop_contact=3;tick();m.stop_contact=0;
  for(int j=0;j<25;++j)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(!m.live);
  // Losing either sensor while inhibited invalidates the stop proof even
  // if feedback recovers on the same clock as permission.
  for(int available:{1,2})for(int phase:{0,1,2}){
    m.permit=0;
    for(int i=0;i<3;i++){
      m.stop_contact=3>>i;m.feedback_ok=(i==phase)?available:3;tick();
    }
    m.feedback_ok=3;m.permit=1;
    for(int j=0;j<25;j++)tick();
    m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
    assert(!m.live);
  }
  // Losing sensor health after clear must invalidate that clear.
  proof();
  for(int j=0;j<25;++j)tick();
  m.clear=1;tick();m.clear=0;tick();
  m.feedback_ok=1;tick();m.feedback_ok=3;tick();
  m.arm=1;tick();m.arm=0;tick();assert(!m.live);
#ifdef WIDE_TEST
  for(int j=0;j<10;j++){
    startup();m.write=1;m.address=j;m.data=32768;tick();m.write=0;tick();
    assert(m.live==(j<3?2:(j>=5 && j<8)?1:3));
  }
#endif
  startup();load();
  for(int j=0;j<14000;j++){
    if(m.sample){for(int k=0;k<100;k++)tick();load();}
    m.read_trace=j&1;tick();
  }
  std::cerr<<"driven "<<driven<<" live "<<int(m.live)<<" fault "<<int(m.fault)<<"\n";
  assert(driven==4095);
  for(int j=0;j<8500;j++){if(m.sample){for(int k=0;k<100;k++)tick();load(true);}tick();assert(m.live==3 && !m.fault);}
  m.lease_ok=1;tick();assert(m.live==1 && m.gates<64);
  m.lease_ok=3;tick();assert(m.live==1);
  for(int j=0;j<4000 && !m.gates;j++)tick();
  assert(m.gates);
  m.stop_contact=1;m.eval();assert(!m.gates && m.fault); // permit stuck high
  m.stop_contact=0;m.safety_ok=0;m.eval();assert(!m.gates && m.fault);
  m.safety_ok=1;m.permit=0;m.eval();assert(!m.gates); // no clock
  tick();m.permit=1;tick();assert(!m.live);
  startup();load();while(!m.sample)tick();tick();load();assert(!m.live);
  startup();m.commit=1;tick();assert(!m.live);m.commit=0;
  startup();load();for(int j=0;j<4000;j++)tick();
  assert(!m.live && !m.gates);
  std::cout<<"PASS both axes, complementary gates, dead time, independent expiry, veto, stale and partial data\n";
}
