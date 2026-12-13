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
void startup(){
  m.permit=0;tick();m.permit=1;
  for(int j=0;j<25;++j)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(m.live==3);
}
void load(){
  m.write=1;
  for(int j=0;j<10;j++){
    m.address=j;
    m.data=j==4?32767:(j==9?32768:0);tick();
  }
  m.write=0;m.commit=1;tick();m.commit=0;tick();
}
int main(){
  m.lease_ok=m.feedback_ok=3;m.rst=1;tick();tick();m.rst=0;
  m.permit=1;m.arm=1;tick();m.arm=0;tick();assert(m.live==0);
  startup();load();
  for(int j=0;j<14000;j++){
    if(m.sample){tick();load();}
    m.read_trace=j&1;tick();
  }
  assert(driven==4095);
  m.lease_ok=1;tick();assert(m.live==1 && m.gates<64);
  m.lease_ok=3;tick();assert(m.live==1);
  for(int j=0;j<4000 && !m.gates;j++)tick();
  assert(m.gates);
  m.permit=0;m.eval();assert(!m.gates); // no clock
  tick();m.permit=1;tick();assert(!m.live);
  startup();m.commit=1;tick();assert(!m.live);m.commit=0;
  startup();load();for(int j=0;j<4000;j++)tick();
  assert(!m.live && !m.gates);
  std::cout<<"PASS both axes, complementary gates, dead time, independent expiry, veto, stale and partial data\n";
}
