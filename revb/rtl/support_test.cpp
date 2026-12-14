#include "Vsupport_guard.h"
#include <cassert>
#include <iostream>
Vsupport_guard g;
void tick(){
  if(g.sample) ++g.sample_id;
  g.clk=0;g.eval();g.clk=1;g.eval();
  assert(!g.motion_allowed || g.release_request);
  if(!g.session || !g.permit || !g.lease_ok || !g.torque_ok || g.rst || g.trip)
    assert(!g.release_request);
}
void init(){
  g.sample_age=0;g.sample_id=65533;g.rst=1;g.session=1;g.sample=0;tick();g.rst=0;tick();assert(g.trip);
  g.session=0;tick();g.session=1;
  g.permit=g.lease_ok=g.torque_ok=g.coherent=1;
  g.sample=g.applied=1;g.released=0;g.request=1;tick();assert(!g.release_request);
  g.request=0;tick();g.request=1;tick();assert(g.release_request && !g.motion_allowed);
}
void opened(){
  init();
  g.applied=0;tick();assert(!g.motion_allowed);
  g.released=1;tick();assert(g.motion_allowed);
}
#include "support_edges.hpp"
int main(){
  // A fresh ID cannot turn an old acquisition into a new observation.
  for(unsigned delay:{1u,36000u,0xffffffffu}){
    opened();g.sample_age=delay;tick();assert(g.trip && !g.motion_allowed);
  }
  opened();g.session=0;tick();g.session=1;tick();assert(g.trip); // already released
  init();g.session=0;tick();g.session=1;g.sample_age=1;tick();assert(g.trip);
  // The release observation is newer than the previous capture but was
  // acquired at the release request edge. Reject this apparent completion.
  init();g.session=0;tick();g.session=1;g.sample=0;
  for(int j=0;j<10;++j)tick();
  g.sample=1;g.request=0;g.sample_age=3;tick();
  g.request=1;tick();assert(g.release_request);
  g.applied=0;g.released=1;g.sample_age=1;tick();assert(g.trip && !g.motion_allowed);
  // A delayed, ordered sample must consume the corresponding freshness budget.
  opened();g.sample=0;for(int j=0;j<500;++j)tick();
  g.sample=1;g.sample_age=500;tick();assert(g.motion_allowed);
  g.sample=0;
  for(int j=501;j<35999;++j){tick();assert(g.motion_allowed);}
  tick();assert(!g.motion_allowed);
  for(int fault=0;fault<7;fault++){
    opened();
    switch(fault){
      case 0:g.permit=0;break;
      case 1:g.lease_ok=0;break;
      case 2:g.torque_ok=0;break;
      case 3:g.applied=1;break;
      case 4:g.released=0;break;
      case 5:g.request=0;break;
      case 6:g.coherent=0;break;
    }
    g.eval();assert(!g.release_request && !g.motion_allowed);
    tick();assert(g.trip);
    g.permit=g.lease_ok=g.torque_ok=g.coherent=g.released=g.request=1;
    g.applied=0;tick();assert(!g.release_request && g.trip);
  }
  for(int offset:{0,32768,65535}){
    opened();g.sample_id+=offset-1;tick();assert(g.trip && !g.motion_allowed);
  }
  opened();g.sample=0;
  for(int j=1;j<35999;++j){tick();assert(g.motion_allowed);}
  tick();assert(!g.motion_allowed);g.sample=1;tick();assert(g.trip);
  init();g.applied=0;g.sample=0;
  for(int j=1;j<719999;++j){g.sample=(j%18000==0);tick();assert(g.release_request);}
  tick();assert(!g.release_request);g.sample=g.released=1;tick();assert(g.trip);
  opened();
  for(int j=0;j<740000;++j){g.sample=(j%18000==0);tick();assert(g.motion_allowed);}
  support_edges();
  std::cout<<"PASS loaded handoff, veto, stuck request, stale sample and release deadline\n";
}
