// Internal synchronous shift fixture only. No physical I/O assumptions.
#include "Vfit.h"
#include <cassert>
#include <iostream>
Vfit m;
bool locked=true;
unsigned seen=0;
void tick(){
  m.clk=0;m.eval();m.clk=1;m.eval();
  if(locked)assert(!m.gates && !m.release_request);
  for(int bit=0;bit<12;bit++){
    if(m.gates&(1<<bit))assert(m.release_request&(1<<(bit/6)));
  }
  seen|=m.gates;
}
void send(unsigned packet){
  m.shift=1;
  for(int i=19;i>=0;i--){m.din=(packet>>i)&1;tick();}
  m.shift=0;
}
unsigned readback(unsigned address){
  send(address);
  m.read_trace=1;tick();m.read_trace=0;tick();tick();
  unsigned word=0;
  m.shift=1;m.din=0;
  for(int i=0;i<16;i++){word=(word<<1)|m.dout;tick();}
  m.shift=0;
  return word;
}
void write_word(unsigned address,int value){
  send((address<<16)|(value&65535));
  m.write=1;tick();m.write=0;tick();
}
void start(){
  m.rst=1;m.permit=m.arm=m.clear=m.clear_event=0;
  m.lease_ok=m.feedback_ok=m.stop_contact=m.torque_ok=3;
  m.safety_ok=1;tick();tick();m.rst=0;tick();
  m.stop_contact=0;m.permit=1;
  for(int j=0;j<30;j++)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(m.live==3);
  assert(readback(0x4000)==0 && readback(0x4001)==0);
}
void transfer(unsigned id,bool request,bool opened,bool handle){
  // Two synchronous samples shifted MSB first. The input proofs are synthetic.
  unsigned words[4]={id|(id<<16),109,109,15u|(request?48u:0u)|
      (opened?768u:192u)|(handle?3072u:0u)};
  m.support_shift=1;
  for(int i=107;i>=0;i--){m.din=(words[i/32]>>(i%32))&1;tick();}
  m.support_shift=0;m.support_load=1;tick();m.support_load=0;tick();
  assert(m.live==3 && !m.gates);
}
void command(){
  for(int i=0;i<10;i++)write_word(i,i==4?256:i==9?-256:0);
  m.commit=1;tick();m.commit=0;tick();
}
void active_fault(){
  start();locked=false;
  transfer(1,false,false,false);
  transfer(2,true,false,false);
  assert(m.release_request==3);
  transfer(3,true,true,false);
  transfer(4,true,true,true);
  command();
  seen=0;
  for(int cycle=0;cycle<4;cycle++){
    for(int i=0;i<1801 && !m.sample;i++)tick();
    assert(m.sample && m.live==3);
    for(int i=0;i<100;i++)tick();
    command();
  }
  assert(seen==4095);
  write_word(6,-18000);
  assert(m.live==1 && m.release_request==1 && !(m.gates>>6));
  assert(readback(0x4000)==((-18000)&65535) && readback(0x4001)==22);
  assert(readback(0x2001)==0x48); // support veto and second-axis loss
  m.permit=0;m.eval();assert(!m.gates && !m.release_request);
  tick();assert(!m.live);
  // Wait through the entire 50-record post-trigger window.
  for(int i=0;i<910000 && !m.frozen;i++)tick();
  assert(m.frozen && readback(0x2001)==0x48);
  m.permit=1;tick();tick();
  m.clear_event=1;tick();m.clear_event=0;tick();
  assert(!m.frozen && !m.live && !m.gates && !m.release_request);
  assert(readback(0x2001)==0 && readback(0x2000)==0);
  assert(readback(0x4000)==((-18000)&65535) && readback(0x4001)==22);
}
int main(){
  for(int address:{0,1,2,5,6,7})for(int code:{-32768,-18000,18000,32767}){
    start();
    write_word(3,-32768);write_word(9,32767);
    write_word(address,-15887);
    assert(m.live==3 && readback(0x4001)==0);
    write_word(address,code);
    assert(m.live==(address<5?2:1));
    write_word(address<5?5:0,19000);
    assert(!m.live);
    m.clear_event=1;tick();m.clear_event=0;tick();
    assert(readback(0x4000)==unsigned(code&65535));
    assert(readback(0x4001)==unsigned(address+16+(std::abs(code)>=29790?32:0)));
    assert((readback(0x2001)&0xff)!=0); // independent first-fault capture
  }
  active_fault();
  std::cout<<"PASS serial support handoff, active veto, 24 serial raw faults, isolation, retention and reset\n";
}
