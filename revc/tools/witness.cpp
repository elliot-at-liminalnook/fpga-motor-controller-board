#include "../plant/witness.hpp"
#include <iomanip>
#include <iostream>
#include <string>
using namespace bench;

void run(std::string name) {
    Range p;
    p.read(std::cin);
    Lab x;
    p.init(x,drive::Spec::DYNO);
    int n,mask,kcl,cycles,event,start,ramp;
    double lag,probe,offset,angle,w,amps;
    std::string mode;
    if(!(std::cin>>n>>mask>>kcl>>lag>>probe>>offset>>angle>>w>>amps
         >>cycles>>event>>start>>ramp>>mode) || cycles<=event || start<0 || ramp<1)
        throw std::logic_error("monitor test");
    WitnessSensor second;
    second.prepare(x,p,n,lag,probe,offset,mask,kcl);
    x.preamble(3,angle*pi/180.);
    FixtureTrip trip;
    Input in;
    int first=-1,go=-1,alarm=-1,stopped=-1,last=-1,legacy=-1;
    int a_live=-1,b_live=-1,b_off=-1,reason=0;
    double q=0,b=0,seen=0,peak=0,phase=0,max_a=0,max_b=0,early=0.;
    int bad_sum=0;
    for(int k=0;k<(cycles+2)*ticks_per_period;k++) {
        if(first<0 && x.m.epoch==ticks_per_period-1) first=k;
        int at=k-first,j=at%ticks_per_period,period=at/ticks_per_period;
        in.writes=0;
        if(first>=0 && j==0) {
            double a=amps*std::clamp((period-start+1.)/ramp,0.,1.);
            in.amps[0]=p.word(a);in.amps[1]=p.word(-a);
            in.writes=3;
        }
        if(first<0 && k==0) in.writes=3;
        if(first>=0 && period==event && j==0) go=k;
        bool active=go>=0;
        double omega=w*std::clamp((at*tick_s-.0005)/.0015,0.,1.);
        x.motor[0].joint.w=omega;x.motor[1].joint.w=-omega;
        if(active) {
            x.fault.delayed=mode=="delay";
            x.fault.flip_current=mode=="sign";
            x.fault.swap_phases=mode=="leads";
            x.fault.swap_pins=mode=="pins";
            double base=p.shunt/.0005*p.probe_ratio;
            if(mode=="common" || mode=="half")
                for(int h=0;h<3;h++) x.gain[h]=.5*base;
            if(mode=="leg") x.gain[2]=.5*base;
            if(mode=="over") for(int h=0;h<3;h++) x.gain[h]=1.2*base;
        }
        x.step(in);
        second.update(x,active && mode=="lost",active && mode=="repeated",
                      active && mode=="frozen",active && mode=="common",.5);
        trip.update(x,p);
        if(first<0) continue;
        if(j!=x.m.epoch) throw std::logic_error("phase");
        if(x.m.live&1) a_live=at;
        if(x.m.live&2) b_live=at;
        if(a_live>=0 && !(x.m.live&1) && stopped<0) stopped=at;
        if(b_live>=0 && !(x.m.live&2) && b_off<0) b_off=at;
        if(x.m.witness_failure&15) {
            if(alarm<0) {alarm=at;reason=x.m.witness_failure&15;}
            if((x.m.live&1) && (x.cmd&63))
                throw std::logic_error("digital guard failed to veto gate command");
        }
        if(x.branches!=3 && legacy<0) legacy=at;
        if((x.power_switch&63) || (x.bridge.moves.before&63)) last=at;
        if((x.m.live&1) && x.m.sample) {
            double factor=p.span/32768.;
            max_a=std::max(max_a,(x.m.witness_distance&131071)*factor);
            max_b=std::max(max_b,(x.m.witness_distance>>17)*factor);
            if(x.m.witness_kcl&1) ++bad_sum;
        }
        if(active) {
            peak=std::max(peak,x.mean[0].phase);
            phase=std::max(phase,std::max(x.mean[0].hi,-x.mean[0].lo));
            if(!x.m.witness_failure) early=std::max(early,x.mean[0].phase);
        }
        if(period>=cycles-20) {
            q+=x.mean[0].q;b+=x.mean[1].q;
            seen+=p.physical(x.sampled_q[0]);
        }
        if(period==cycles-1 && j==ticks_per_period-1) {
            if(a_live<0 || b_live<0 || go<0) throw std::logic_error("drive failed to start");
            std::cout<<name<<" "<<alarm<<" "<<reason<<" "<<stopped<<" "<<last<<" "<<b_off<<" "
                <<legacy<<" "<<trip.onset<<" "<<unsigned(x.m.live)<<" "<<unsigned(x.m.witness_failure)<<" "
                <<peak<<" "<<phase<<" "<<early<<" "<<max_a<<" "<<max_b<<" "<<bad_sum<<" "
                <<q/(20*ticks_per_period)<<" "<<b/(20*ticks_per_period)<<" "
                <<seen/(20*ticks_per_period)<<"\n";
            return;
        }
    }
    throw std::logic_error("no data");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
}
