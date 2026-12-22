// A bought drive's real control code in the pinned friction-free clamp test.
// Motor, winding solver, finger spring, shaft torque sensor and 2 kHz outer force
// task are the pinned Revision C files, unmodified. Only the electronics between
// the current request and the winding voltage are replaced, by a bench adapter
// (bench/bm_api.h) loaded from a shared library.
// Input is key=value on the command line. Output is one line per 50 us frame.
#include "plant/motor.hpp"
#include "plant/dynamometer.hpp"
#include "bm_api.h"
#include <dlfcn.h>
#include <deque>
#include <map>
#include <vector>
#include <algorithm>
#include <sstream>
#include <cstdio>
struct Normal { uint64_t s; double u(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*0x1p-53;}
  double operator()(){return std::sqrt(-2*std::log(u()+1e-300))*std::cos(6.283185307179586*u());} };
int main(int argc,char** argv){
  std::map<std::string,std::string> a; std::vector<std::pair<std::string,double>> opt;
  for(int i=2;i<argc;i++){std::string s=argv[i];auto p=s.find('=');std::string k=s.substr(0,p),v=s.substr(p+1);
    if(k.rfind("opt:",0)==0)opt.push_back({k.substr(4),std::stod(v)});else a[k]=v;}
  auto num=[&](const char* k,double d){auto it=a.find(k);if(it==a.end())return d;double v=std::stod(it->second);a.erase(it);return v;};
  void* so=dlopen(argv[1],RTLD_NOW);if(!so){std::fprintf(stderr,"%s\n",dlerror());return 2;}
  auto get=(const bm_api*(*)())dlsym(so,"bm_get_api");const bm_api* api=get();
  if(api->abi!=BM_ABI)return 3;
  for(auto& o:opt)if(api->set_option(o.first.c_str(),o.second)!=0){std::fprintf(stderr,"option %s\n",o.first.c_str());return 4;}
  const int frames=num("frames",8000);const double noise=num("noise",0),amp=num("amp",.0007),pre=num("preload",.14),drag=num("drag",0),
    eff=num("eff",1),tn=num("torque_noise",.37),bw=num("bw",200),off=num("offset_a",0),dead=num("dead",-1),shunt=num("shunt",0),shape=num("shape",1),lead=num("lead_deg",0),w=num("wind",1),rerr=num("r_err",0),lerr=num("l_err",0);
  const int outer=num("force",1);const uint64_t seed=num("seed",1);const int mode=num("torque_mode",0)?BM_TORQUE:BM_CURRENT;const int host=num("host_frames",1);
  const double ki=num("ki",5),kp=num("kp",.05);
  bm_board b;api->board(&b);if(dead>=0)b.deadtime_s=dead;
  // A changed sense resistor also needs opt:servo.current_sense_ohm, a stock moteus setting.
  const double rs=shunt>0?shunt:b.shunt_ohm;
  drive::Motor m;auto& s=m.p;   // P profile, as in the pinned stimulus line
  s.R=.35/(w*w);s.L=900e-6/(w*w);s.Kt=.02/w; // w: same copper, fewer turns, w times the current
  s.gear=10;s.efficiency=.7;s.inertia=.0005;s.wire_R=.01;s.shunt_R=rs;s.switch_R=.0067425;s.pole_C=1.1e-9;s.diode_V=2.5;
  s.mode=drive::Spec::DYNO;
  dyno::Fixture d;{std::ostringstream q;q.precision(17);q<<(outer?2:0)<<" "<<(outer?5:0)<<" "<<pre<<" "<<amp<<" 0 0 "<<tn<<" 0 "<<drag<<" 1.0 3000.0 ok 2000 50";
    std::istringstream in(q.str());d.read(in,m,5.*w,8.*w,24.);}
  // guard 5: correction limits and angle check on. The torque-balance watchdog (bit 2)
  // assumes the pinned current estimate and is left out.
  // The correction limit keeps the pinned 70% figure. Friction below is separate.
  d.stand.s.efficiency=eff;
  d.task.s.ki=ki;d.task.s.kp=kp;s.check();
  const double rc0=s.R+.0067425,lc0=s.L;s.R*=1+rerr;s.L*=1+lerr;  // the drive is told the nominal values
  if(!a.empty()){std::fprintf(stderr,"unknown key %s\n",a.begin()->first.c_str());return 5;}
  const double half=.5/b.pwm_hz,lsb=b.adc_vref/4096./rs/b.csa_gain;Normal rng{0x9E3779B97F4A7C15ull^(seed*0xD1342543DE82EF95ull)};for(int i=0;i<20;i++)rng.u();
  bm_config c{};c.pole_pairs=7;c.r_ohm=rc0;c.l_h=lc0;c.kt_nm_a=s.Kt;c.flux_wb=s.Kt/10.5;c.vbus_nominal=24;c.i_max_a=5*w;c.v_max_v=24;c.current_bw_hz=bw;
  c.enc_cpr=4096;c.enc_sign=1;c.enc_elec_offset_rad=0;c.kp_nm_rad=0;c.kd_nm_s_rad=0;
  // The harness calibration averages many readings, so the offset it reports carries the true zero.
  const double bias=b.csa_bias_v/b.adc_vref*4096.;for(double& o:c.adc_offset_code)o=bias;
  int rc=api->init(&b,&c);if(rc){std::fprintf(stderr,"init %d\n",rc);return 6;}
  std::fprintf(stderr,"%s pwm %.0f control %.0f lsb_mA %.3f dead_ns %.0f\n",api->name,b.pwm_hz,1/(half*b.control_halves),lsb*1e3,b.deadtime_s*1e9);
  double t=0;long hk=0;           // time, half-period index
  double duty[3]={.5,.5,.5};bool on=false;struct L{long at;bm_out o;};std::deque<L> pend;double req=0,tele=0;long ne=0;
  double q=0;int frame=0;unsigned gate=0;double tframe=0;d.start=.060;
  d.start-=lead/360./50.;d.change*=shape; // host pre-shaping of the 50 Hz request
  const double end=frames*effort::h;double last[3]={};int fault=0;
  // Settle electronics for 100 ms with a zero command before the test clock starts.
  const long warm=std::lround(std::ceil(.1/(half*2))*2);hk=-warm;
  auto control=[&](double now){
    bm_obs o{};o.seq=ne;for(int k=0;k<3;k++){double i=m.i[k]+off*(k==0);if(k>=b.current_channels&&!b.sense_mask)continue;if(b.sense_mask&&!((b.sense_mask>>k)&1))continue;
      if(b.low_side_sense&&on&&!(gate&(1u<<k)))i=0;
      o.adc_i[k]=std::clamp<long>(std::lround(bias+i/lsb+noise*rng()),0,4095);}
    o.adc_vbus=std::lround(24./b.vbus_scale/b.adc_vref*4096.);double th=m.theta()/drive::tau;th-=std::floor(th);
    // Round to the nearest count, as the pinned Arm path does.
    o.enc=unsigned(std::lround(th*4096.))&4095u;o.enc_ok=1;o.temp_fet_c=o.temp_motor_c=25;
    bm_cmd cc{};cc.mode=mode;cc.iq_a=req;cc.torque_nm=req*s.Kt;api->command(&cc);
    bm_out x{};if(api->step(&o,&x))fault|=1;++ne;long at=hk+(x.latch_halves>0?x.latch_halves:b.latch_halves);
    while(!pend.empty()&&pend.back().at>=at)pend.pop_back();pend.push_back({at,x});
    bm_tele te;api->telemetry(&te);tele=te.iq_a;if(te.fault)fault=te.fault;};
  bool moving=false;
  // One half period: from valley to peak or peak to valley. Valley at even hk.
  auto advance=[&](double dt){ // constant gates
    while(dt>1e-13){double step=std::min(dt,.8e-6);if(moving)step=std::min(step,tframe+effort::h-t);if(step<1e-14)step=1e-14;
      m.step(gate,24.,0.,step);
      if(moving){d.advance(m,step,gate);q+=m.iq*step/effort::h;}
      t+=step;dt-=step;
      if(moving&&t>=tframe+effort::h-1e-12){ // frame end
        double y=d.moment;printf("0 %d %.9g %.9g %.9g %.9g %.9g %.9g %.9g %d %d\n",frame,d.target,d.u,q,tele,y,d.seen,d.stand.body.rotor.w,d.task.trip,fault);
        q=0;++frame;tframe=frame*effort::h;t=tframe;if(frame>=frames)return;
        double out=std::round(d.stand.body.output.q*65536./drive::tau)*drive::tau/65536.;
        double r=d.begin(frame,tele,out);if(outer&&frame%host==0)req=std::nearbyint(r*1e6)*1e-6;else if(!outer)req=d.target/(10*s.Kt);}
    }};
  while(t<end&&frame<frames){
    if(hk==0&&!moving){moving=true;t=0;tframe=0;double r=d.begin(0,tele,0);req=outer?r:0;}
    if(!moving)t=0;
    while(!pend.empty()&&pend.front().at<=hk){on=pend.front().o.enable;for(int k=0;k<3;k++)duty[k]=pend.front().o.brake?0:std::clamp(pend.front().o.duty[k],0.,1.);pend.pop_front();}
    const bool valley=((hk%2)+2)%2==0;
    if(((hk%b.control_halves)+b.control_halves)%b.control_halves==0)control(t);
    // Edge time inside this half for each leg. Dead time opens the leg before the new device closes.
    struct E{double t;int k;int what;};std::vector<E> ev;for(int k=0;k<3;k++){
      double hi=duty[k]*half;double e=valley?half-hi:hi; // valley half: low first, then high
      if(!on)continue;ev.push_back({e,k,0});ev.push_back({std::min(half,e+b.deadtime_s),k,valley?2:1});}
    if(!on)gate=0;else for(int k=0;k<3;k++){ // state at the start of the half
      bool h=valley?duty[k]>=1.:duty[k]>0.;gate&=~(9u<<k);gate|=(h?8u:1u)<<k;}
    std::sort(ev.begin(),ev.end(),[](const E&x,const E&y){return x.t==y.t?x.what<y.what:x.t<y.t;});
    double at=0;for(auto& e:ev){if(e.t>=half)break;advance(e.t-at);at=e.t;if(frame>=frames)break;
      if(e.what==0)gate&=~(9u<<e.k);else gate|=(e.what==2?8u:1u)<<e.k;}
    if(frame<frames)advance(half-at);
    ++hk;
  }
  if(fault){std::fprintf(stderr,"fault %d\n",fault);return 7;}
}
