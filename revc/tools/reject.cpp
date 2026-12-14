#include "../plant/lab.hpp"
#include "../plant/supply.hpp"
#include <iostream>
#include <iomanip>
#include <string>

struct Tap final : bench::Hook {
    bench::Lab& lab;
    supply::Rail r;
    supply::Guard guard;
    double time=0.,resistor=0.,first=-1.,last=-1.;
    explicit Tap(bench::Lab& x):lab(x) {lab.cosim=this;}
    void exchange(drive::Motor* x,const double*,double dt) override {
        r.g=(resistor<0 && !r.connected)?-1./resistor:((resistor>0. && guard.burning)?1./resistor:0.);
        r.advance(x[0].dc_A+x[1].dc_A,dt);
        time+=dt;
        guard.advance(r.voltage,time,dt);
        lab.vbus=r.voltage;
        if(guard.latch) lab.pcb.VOLT_OK=false;
        if(lab.power_switch!=0) {
            if(first<0) first=time-dt;
            last=time;
        }
    }
};
static void run(std::string name) {
    using namespace bench;
    Lab lab;
    Tap t(lab);
    auto& r=t.r;
    auto& g=t.guard;
    int veto,clock,when,after,decimate,mask;
    int contact_us,contact_mask,monitor,failed;
    supply::Health health;
    double A,B,speed,roll;
    if(!(std::cin>>mask>>when>>after>>decimate>>A>>B>>speed>>roll>>r.source>>r.C>>r.bulk>>r.Rb
          >>r.Lb>>r.R>>r.L>>t.resistor>>g.start>>g.end>>g.switch_time>>g.top>>g.bottom>>g.latency
          >>g.tau>>veto>>clock>>lab.substeps>>contact_us>>contact_mask>>monitor>>failed>>health.right_limit)) throw std::logic_error("test arguments");
    health.use_contact=contact_us>=0;
    health.use_monitor=monitor;
    health.failed_sensor=failed;
    g.veto=veto;
    r.prepare();
    g.sense=lab.vbus=r.source;
    double start=r.energy();
    lab.pcb.shaped=true;
    for(auto& x:lab.motor) {
        x.p.mode=drive::Spec::DYNO;
        x.p.wire_R=.001;
    }
    lab.preamble(mask,roll*pi/180.);
    Input input;
    input.mask=mask;
    int trip=-1,cut=-1,finish=-1,limit=-1,initial=-1;
    double prior_speed=0.,prior[2]{},tail[2]{},preload=0.,pre_return=0.;
    double at_open=0.,feed=0.,sink_at=0.,port_at=0.,before=0.,stored_at=0.,vmax=-1.,vmin=1000.;
    double max_phase=0.,maxerr=0.,bulk_amps=0.,maxE=0.;
    double pre_bulk=0.,bulk_at=0.,post_err=0.,peak_mid=0.,top_rail=-1.e9,low_rail=1.e9;
    unsigned prior_pulses=0;
    int final_n=0;
    int event=when*ticks_us,total=(when+after)*ticks_us;
    if(event<1500*ticks_us || after<=100) throw std::logic_error("time horizon");
    for(int k=0;k<total;++k) {
        if(k==event-18000) pre_bulk=r.bulk_i2;
        if(k==event) {
            bulk_at=r.bulk_i2;
            prior_pulses=g.pulses;
            post_err=r.delta_port;
            before=r.peak;
            at_open=r.voltage;
            feed=r.feed;
            sink_at=r.sink;
            port_at=r.port;
            stored_at=r.energy();
            initial=lab.m.live;
            r.open();
            lab.fault.clock=clock;
        }
        bool contact=contact_us<0 || k<event+contact_us*ticks_us;
        health.advance(t.time,contact,g.burning,r.g*r.voltage);
        if(health.cause) lab.pcb.external&=~unsigned(health.cause==1?contact_mask:3);
        input.writes=k%(250*ticks_us)==0?3:0;
        input.amps[0]=k>=500*ticks_us && (mask&1)?A:0.;
        input.amps[1]=k>=500*ticks_us && (mask&2)?B:0.;
        // Virtual dynamometer ramps from rest while the controller is live.
        double w=speed*std::clamp((k*tick_s-.0005)/.0015,0.,1.);
        for(int j=0;j<2;j++) lab.motor[j].joint.w=mask&(1<<j)?w:0.;
        auto prior_motors=std::make_pair(lab.motor[0].caps.v,lab.motor[1].caps.v);
        try {
            lab.step(input);
        } catch(const std::exception& fault) {
            std::cerr<<std::setprecision(15)<<name<<" "<<k<<" t="<<t.time<<" bus="<<r.voltage
                <<" gates="<<lab.power_switch<<" "<<fault.what()<<"\n";
            for(const auto& m:lab.motor) {
                std::cerr<<"kcl="<<m.kcl<<" currents";
                for(double i:m.i) std::cerr<<" "<<i;
                std::cerr<<" poles";
                for(double v:m.caps.v) std::cerr<<" "<<v;
                std::cerr<<"\n";
            }
            for(auto v: {prior_motors.first,prior_motors.second}) {
                std::cerr<<"prior poles";
                for(double u:v) std::cerr<<" "<<u;
                std::cerr<<"\n";
            }
            throw;
        }
        if(g.latch && trip<0) trip=k;
        if(!lab.pcb.GRANTED && cut<0) cut=k;
        if(lab.m.live==mask && finish<0) finish=k;
        if(k>=event) {
            vmax=std::max(vmax,r.voltage);
            vmin=std::min(vmin,r.voltage);
            bulk_amps=std::max(bulk_amps,std::abs(r.ib));
            maxE=std::max(maxE,std::abs(r.energy()-stored_at));
            for(auto& m:lab.motor) max_phase=std::max(max_phase,drive::maxabs(m.i));
            if(limit<0 && r.voltage>=46.) limit=k;
        }
        if(k>=event-18'000 && k<event) {
            for(int j=0;j<2;j++) prior[j]+=lab.mean[j].q/18000.;
            prior_speed+=w/18000.;
            preload+=r.feed/18000.;
            top_rail=std::max(top_rail,r.voltage); low_rail=std::min(low_rail,r.voltage);
            peak_mid=std::max(peak_mid,std::abs(r.ib));
            pre_return+=r.source*r.feed/18000.;
        }
        if(k>=total-3600) for(int j=0;j<2;j++) tail[j]+=lab.mean[j].q/3600.;
        maxerr=std::max(maxerr,std::abs(r.error(start)));
        if(decimate && (k-event)%decimate==0 && k>=event-9000) {
            std::cout<<"T "<<name<<" "<<(k-event+1)/36.<<" "<<r.voltage<<" "<<r.stored
                <<" "<<r.ib<<" "<<r.feed<<" "<<g.sense<<" "<<r.g<<" "<<g.latch
                <<" "<<lab.pcb.GRANTED<<" "<<unsigned(lab.m.live)<<" "<<lab.power_switch
                <<" "<<lab.motor[0].iq<<" "<<lab.motor[1].iq<<" "<<lab.motor[0].i[0]
                <<" "<<lab.motor[1].i[0]<<" "<<r.sink<<" "<<r.port<<"\n";
        }
        final_n=k+1;
        if(r.voltage>80. || r.voltage<12.) break;
    }
    auto us=[&](int k){return k<0?-9999.:(k+1-event)/36.;};
    auto dt=[&](double s){return s<0.?-9999.:s*1e6-when;};
    double port=lab.motor[0].e.dc+lab.motor[1].e.dc;
    std::cout<<"R "<<name<<" "<<initial<<" "<<prior[0]<<" "<<prior[1]<<" "<<prior_speed
        <<" "<<before<<" "<<at_open<<" "<<feed<<" "<<preload<<" "<<pre_return
        <<" "<<vmin<<" "<<vmax<<" "<<r.voltage<<" "<<dt(g.at)<<" "<<g.reason
        <<" "<<us(trip)<<" "<<us(cut)<<" "<<dt(t.last)<<" "<<us(limit)<<" "
        <<r.interruption<<" "<<r.port-port_at<<" "<<r.sink-sink_at<<" "<<r.energy()-stored_at
        <<" "<<r.bulk_loss<<" "<<maxerr<<" "<<r.delta_port<<" "<<(r.port-r.delta_port-port)
        <<" "<<r.Ib<<" "<<r.If<<" "<<bulk_amps<<" "<<maxE<<" "<<max_phase<<" "<<g.pulses
        <<" "<<tail[0]<<" "<<tail[1]<<" "<<int(lab.m.live)<<" "<<lab.pcb.GRANTED
        <<" "<<int(lab.m.feedback_ok)<<" "<<us(final_n-1)<<" "<<us(finish)
        <<" "<<lab.over<<" "<<int(lab.m.index_error)<<" "<<int(lab.m.disagree)<<" "
        <<std::sqrt((bulk_at-pre_bulk)/.0005)<<" "
        <<std::sqrt((r.bulk_i2-bulk_at)/((final_n-event)*tick_s))<<" "
        <<top_rail<<" "<<low_rail<<" "<<peak_mid<<" "<<r.delta_port-post_err<<" "<<prior_pulses
        <<" "<<r.bulk_loss-r.Rb*bulk_at<<" "<<dt(health.observed)<<" "<<health.cause<<" "<<1.e6*health.on<<"\n";
}
int main() {
    std::cout<<std::setprecision(13);
    std::string name;
    while(std::cin>>name) run(name);
    return 0;
}
