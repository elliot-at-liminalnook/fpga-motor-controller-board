// Boundary vectors for support_guard. These exercise the real counter widths.
// Use external pins and published cycle counts only. The existing tick function
// advances sample_id on each strobe.
static void inactive_session(){
  g.session=0;g.rst=0;g.sample=0;g.sample_id=0;g.sample_age=0;
  g.applied=g.released=g.request=0;
  g.permit=g.lease_ok=g.torque_ok=g.coherent=1;
  tick();
  assert(!g.trip && !g.release_request && !g.motion_allowed);
  g.session=1;
}

static void idle_for(unsigned cycles){
  g.sample=0;
  for(unsigned k=0;k<cycles;k++){
    tick();
    assert(!g.trip);
  }
}

static void support_edges(){
  // Reset is not a sample of an inactive session. Deasserting reset
  // directly into an active session must leave motion blocked.
  inactive_session();
  g.rst=1;g.session=0;tick();
  g.rst=0;g.session=1;tick();
  assert(g.trip && !g.release_request && !g.motion_allowed);

  // An ordered intermediate observation still in flight at the request
  // may confirm "applied". Only a release must postdate the request.
  inactive_session();idle_for(3);
  g.sample=g.applied=1;g.sample_age=3;tick();
  g.request=1;tick();assert(g.release_request);
  tick();assert(!g.trip && g.release_request && !g.motion_allowed);
  g.applied=0;g.released=1;g.sample_age=0;tick();
  assert(g.motion_allowed && !g.trip);

  // A release sampled on the last permitted edge must not time out
  // after the handoff. The primary late case checks one edge later.
  init();g.applied=0;
  for(int j=1;j<719999;++j){
    g.sample=(j%18000==0);tick();
    assert(g.release_request && !g.motion_allowed && !g.trip);
  }
  g.released=g.sample=1;tick();
  assert(g.motion_allowed && !g.trip);
  tick();assert(g.motion_allowed && !g.trip);

  // A release request needs previously observed support and a new rising
  // request while still applied. A false or unsampled preparation cannot arm.
  for(unsigned attempt=0;attempt<3;attempt++){
    inactive_session();
    g.sample=attempt!=0;g.applied=attempt!=1;tick();
    g.sample=g.request=1;g.applied=attempt!=2;tick();
    assert(!g.trip && !g.motion_allowed && !g.release_request);
    g.applied=1;tick();
    assert(!g.trip && !g.release_request);
    g.request=0;tick();g.request=1;tick();
    assert(!g.trip && g.release_request && !g.motion_allowed);
  }
  inactive_session();
  g.sample=g.released=1;tick();
  assert(g.trip && !g.release_request);
  // Tripping before release must latch even if permission later returns.
  for(int condition=0;condition<7;condition++){
    init();g.sample=0;
    switch(condition){
      case 0:g.torque_ok=0;break;
      case 1:g.permit=0;break;
      case 2:g.lease_ok=0;break;
      case 3:g.sample=1;g.request=0;break;
      case 4:g.sample=1;g.coherent=0;break;
      case 5:g.rst=1;break;
      case 6:g.session=0;break;
    }
    g.eval();assert(!g.release_request && !g.motion_allowed);
    tick();assert(bool(g.trip)==(condition<5));
    if(condition<5){
      g.permit=g.lease_ok=g.torque_ok=g.coherent=g.request=1;
      tick();assert(g.trip && !g.release_request);
    }
  }
  opened();g.sample=0;
  g.coherent=g.request=g.released=0;g.applied=1;tick();
  assert(!g.trip && g.motion_allowed); // no observation, no state change
  g.sample=1;tick();assert(g.trip && !g.motion_allowed);
  // Each bit of a nonzero forward delta is legal up to +32767. Test
  // duplicated and backward IDs from several unrelated starting points.
  for(unsigned b=0;b<16;b++){
    unsigned step=1u<<b;
    for(unsigned offset:{step,32767u,32768u+step-1,0u}){
      unsigned prior=(step^0xa35b)&65535u;
      inactive_session();
      g.sample=g.applied=1;g.sample_id=prior-1;tick();
      assert(!g.trip && !g.release_request);
      g.request=1;g.sample_id=(prior+offset-1)&65535u;tick();
      bool valid=offset>0 && offset<32768;
      assert(bool(g.trip)==!valid && bool(g.release_request)==valid);
      if(valid){
        g.applied=0;g.released=1;tick();
        assert(g.motion_allowed && !g.trip);
      }
    }
  }
  for(unsigned bit=0;bit<32;bit++){
    inactive_session();
    g.sample=g.applied=1;g.sample_age=1u<<bit;tick();
    assert(g.trip);
  }
  for(unsigned bit=0;bit<16;bit++){
    unsigned gap=1u<<bit;
    // At edge gap, age gap denotes the first active session edge.
    for(unsigned late=0;late<=1;late++){
      inactive_session();idle_for(gap);
      g.sample=g.applied=1;g.sample_age=gap+late;tick();
      assert(bool(g.trip)==bool(late));
      if(!late){
        // A second capture must be strictly newer than the first.
        g.request=1;g.sample_age=gap;tick();
        assert(!g.trip && g.release_request);
        g.sample_age=gap+1;tick();
        assert(g.trip);
      }
    }
    // The release observation must be newer than the request itself.
    for(unsigned late=0;late<=1;late++){
      inactive_session();idle_for(1);
      g.sample=g.applied=1;g.sample_age=1;tick();
      g.request=1;tick();assert(!g.trip && g.release_request);
      idle_for(gap);
      g.sample=g.released=1;g.applied=0;g.sample_age=gap+late;tick();
      assert(bool(g.trip)==bool(late) && bool(g.motion_allowed)==!late);
    }
  }
  for(unsigned age:{35998u,35999u,36000u,65535u,65536u}){
    inactive_session();idle_for(65536u+3u);
    g.sample=g.applied=1;g.sample_age=age;tick();
    assert(bool(g.trip)==(age>=36000u));
    g.sample=0;tick();
    assert(bool(g.trip)==(age>=35999u));
  }
}
