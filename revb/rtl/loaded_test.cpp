#include "Vloaded_pair.h"
#include <cassert>
#include <iostream>
Vloaded_pair m;
unsigned seen;
int age[12]={};
void tick(){
  if (m.support_sample&1) m.sample_id=(m.sample_id&0xffff0000)|((m.sample_id+1)&0xffff);
  if (m.support_sample&2) m.sample_id+=65536;
  m.clk=0;m.eval();m.clk=1;m.eval();
  for(int i=0;i<12;i++){
    int peer=i%6<3?i+3:i-3;
    if(m.gates&(1<<i)){
      assert((m.admitted & (1<<(i/6))) && !(m.gates&(1<<peer)) && age[peer]>=24);
      age[i]=0;
    }else age[i]++;
  }
  seen|=m.gates;
}
void words(int start,int end){
  m.write=1;
  for(int i=start;i<end;i++){
    m.address=i;m.data=(i==4?256:i==9?65280:0);tick();
  }
  m.write=0;
}
void commit(){m.commit=1;tick();m.commit=0;tick();}
void load(){words(0,10);commit();}
void start(){
  m.safety_ok=1;m.stop_contact=0;m.permit=0;m.rst=1;
  m.arm=m.clear=m.write=m.commit=m.support_sample=m.released=m.transfer_request=0;
  m.lease_ok=m.feedback_ok=m.coherent=m.torque_ok=m.applied=3;
  m.sample_id=m.sample_age=0;m.handle_ok=3;tick();tick();
  m.rst=0;m.stop_contact=3;tick();m.stop_contact=0;tick();m.permit=1;
  for(int i=0;i<30;i++)tick();
  m.clear=1;tick();m.clear=0;tick();m.arm=1;tick();m.arm=0;tick();
  assert(m.live==3 && !m.gates && !m.opened);
  m.support_sample=3;tick();
  m.transfer_request=3;tick();assert(m.release_request==3 && !m.opened);
  seen=0;
}
void await_sample(){
  for(int step=0;step<1801 && !m.sample;step++)tick();
  assert(m.sample);
}
void cycles(int count){
  while(count--){
    await_sample();
    for(int j=0;j<100;j++)tick();
    load();
  }
}
void release(){
  m.applied=0;m.released=3;tick();tick();assert(m.opened==3);
}
void active(){
  start();release();
  m.handle_ok=0;tick();m.handle_ok=3;tick();load();
  cycles(4);assert(seen==4095 && m.admitted==3 && !m.fault);
}
#ifdef WIDE_LOADED
void check_range(){
  for(int address=0;address<10;address++){
    active();
    m.address=address;m.data=32768;m.write=1;m.eval();
    if(address%5>=3){
      tick();assert(!m.first_overrange && m.live==3);continue;
    }
    unsigned other=address<5?2:1;
    assert(m.release_request==other);
    assert(!(m.gates&(address<5?63:4032)));
    tick();m.write=0;tick();
    assert(m.live==other && m.first_overrange && m.first_outside);
    assert(m.first_address==address && m.first_raw==32768);
    m.address=(address+5)%10;m.data=18000;m.write=1;tick();m.write=0;tick();
    assert(!m.live && m.first_address==address && m.first_raw==32768);
  }
  for(int code:{-15887,15887,-15888,15888,-29789,29789,-29790,29790}){
    active();
    m.address=0;m.data=code;m.write=1;tick();m.write=0;tick();
    bool reject=std::abs(code)>=15888;
    assert(m.first_overrange==reject && m.live==(reject?2:3));
    assert(m.first_outside==(std::abs(code)>=29790));
    if(reject)assert(m.first_raw==(code&65535));
  }
  // Duplicate writes to a phase may never hide the first excessive sample.
  active();m.address=6;m.data=18000;m.write=1;tick();m.data=0;tick();
  assert(m.live==1 && m.first_overrange && m.first_raw==18000 && !m.first_outside);
  // Conversion must affect only the six measured phase words.
  active();m.write=1;
  for(int i=0;i<10;i++){m.address=i;m.data=32;tick();}
  m.write=0;commit();
  for(int i=0;i<10;i++){
    int word=(m.observation[i/2]>>(16*(i%2)))&65535;
    assert(word==(i%5<3?66:32));
  }
  assert(!m.first_overrange && m.live==3);
}
#endif
int main(){
#ifdef WIDE_LOADED
  check_range();
#endif
  start();load();cycles(4);
  assert(!seen && !m.admitted && m.live==3); // torque commands during transfer
  release();cycles(3);assert(!seen && !m.admitted); // stale handle stays high
  m.handle_ok=0;tick();
  words(0,5);m.handle_ok=3;tick();words(5,10);commit();
  assert(m.admitted==2); // each axis must have five fresh words
  await_sample();
  for(int i=0;i<1100;i++)tick();
  assert(!(seen&63) && (seen>>6));
  load();cycles(4);assert(seen==4095 && m.live==3);
  for(int f=0;f<9;f++){
    active();
    switch(f){
      case 0:m.handle_ok=2;break;
      case 1:m.lease_ok=2;break;
      case 2:m.feedback_ok=2;break;
      case 3:m.torque_ok=2;break;
      case 4:m.applied=1;break;
      case 5:m.coherent=2;break;
      case 6:m.sample_age=1;break;
      case 7:m.sample_id--;break;
      case 8:m.transfer_request=2;break;
    }
    m.eval();
    if(f!=6 && f!=7)assert(!(m.gates&63) && m.release_request==2);
    tick();assert(!(m.gates&63) && m.release_request==2);tick();
    assert(m.live==2 && m.admitted==2);
    m.handle_ok=m.lease_ok=m.feedback_ok=m.torque_ok=m.coherent=m.transfer_request=3;
    m.applied=m.sample_age=0;seen=0;cycles(4);
    assert(seen==4032 && m.live==2); // recovery cannot revive lost axis
  }
  active();m.stop_contact=1;m.eval();assert(!m.gates && !m.release_request);
  tick();m.stop_contact=0;tick();assert(!m.live);
  active();m.support_sample=0;cycles(21);
  assert(!m.gates && !m.live && !m.release_request);
  active();m.commit=1;tick();assert(!m.gates && !m.release_request);
  std::cout<<"PASS loaded pair, fresh handles, split staging, per-axis faults, stale and shared stop\n";
}
