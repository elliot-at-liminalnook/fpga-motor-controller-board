#include "../plant/witness.hpp"
#include <iostream>
#include <iomanip>
#include <string>
using namespace bench;

struct AxisAudit {
    double first=0,initial=0,load=0,peak=0,iq=0,requested=0,max_travel=0,max_speed=0,max_energy=0;
    uint16_t from=0,field=0;
    double rotor=0;
    int ticks=0,observations=0;
    void start(const Lab& x,int a) {
        const auto& m=x.motor[a];
        first=m.joint.q;
        initial=m.e.dc;
        from=x.m.pos>>(16*a);
        field=observed(x.m,5*a+3);
    }
    int moved(const Lab& x,int a) const {
        return int16_t((x.m.pos>>(16*a))-from);
    }
    void audit(const Lab& x,const Range& p,int a) {
        const auto& m=x.motor[a];
        max_travel=std::max(max_travel,std::abs(m.joint.q-first));
        max_speed=std::max(max_speed,std::abs(m.joint.w));
        max_energy=std::max(max_energy,m.e.dc-initial);
        peak=std::max(peak,x.mean[a].phase);
        iq+=x.mean[a].q;
        if(x.m.sample) {
            requested+=p.physical(x.sampled_q[a]);
            rotor=int16_t(observed(x.m,5*a+3)-field)*drive::tau/(65536.*m.p.gear*m.p.poles);
            ++observations;
        }
        ++ticks;
    }
    void report(const Lab& x,int a) const {
        const auto& m=x.motor[a];
        std::cout<<" "<<from<<" "<<field<<" "<<moved(x,a)<<" "<<rotor<<" "
            <<m.joint.q-first<<" "<<max_travel<<" "<<max_speed<<" "<<peak<<" "
            <<iq/ticks<<" "<<requested/observations<<" "<<m.joint.w<<" "
            <<m.e.dc-initial<<" "<<max_energy;
    }
};

void run(std::string name) {
    Range p;
    p.read(std::cin);
    Lab x;
    int route,pulse,reverse,stuck,locked;
    double amps,angle,mass,friction,load;
    if(!(std::cin>>route>>pulse>>reverse>>stuck>>locked>>amps>>angle>>mass>>friction>>load)
       || pulse<5 || !(amps>0 && amps<=.1*p.limit && mass>0 && friction>=0))
        throw std::logic_error("pulse");
    p.init(x,locked?drive::Spec::CLAMP:drive::Spec::FREE);
    for(int a=0;a<2;a++) {
        x.leads[a].route(route);
        x.motor[a].p.inertia*=mass;
        x.motor[a].p.viscous=friction;
    }
    WitnessSensor second;
    second.prepare(x,p,12,500.,1.,0.,3,true);
    x.preamble(3,angle*pi/180.);
    FixtureTrip trip;
    Input in;
    int first=-1,withdraw=-1,limit=-1,last=-1;
    int pre=24,tail=8;
    AxisAudit audit[2];
    int duration=(pre+pulse+tail)*ticks_per_period;
    for(int k=0;k<duration+2*ticks_per_period;k++) {
        if(first<0 && x.m.epoch==ticks_per_period-1) first=k;
        int at=k-first,period=at/ticks_per_period;
        bool active=first>=0 && period>=pre;
        in.writes=0;
        if(first>=0 && at%ticks_per_period==0) {
            double a=active && period<pre+pulse?p.word(amps):0.;
            in.amps[0]=a;in.amps[1]=-a;in.writes=3;
            if(period==pre) {
                if(x.m.live!=3 || !x.pcb.GRANTED) throw std::logic_error("no enable");
                for(int m=0;m<2;m++) audit[m].start(x,m);
            }
        } else if(first<0 && k==0) in.writes=3;
        if(active) {
            in.load[0]=in.load[1]=load;
            x.fault.stuck_joint=stuck&1;
            x.fault.stuck_rotor=stuck&2;
            x.fault.reverse_encoder=reverse;
            for(int a=0;a<2;a++)
                if(std::abs(audit[a].moved(x,a))>=32 && limit<0) limit=at-pre*ticks_per_period;
            // Fixture end and travel stop act through the existing
            // external veto path. No subsequent restart is attempted.
            if(period>=pre+pulse || limit>=0) x.fault.external=true;
        }
        x.step(in);
        second.update(x,false,false,false,false,1.);
        trip.update(x,p);
        if(!active) continue;
        if((x.m.live!=3 || !x.pcb.GRANTED) && withdraw<0) withdraw=at-pre*ticks_per_period;
        if(x.power_switch || x.bridge.moves.before) last=at-pre*ticks_per_period;
        for(int a=0;a<2;a++) audit[a].audit(x,p,a);
        if(at==duration-1) {
            std::cout<<name<<" "<<withdraw<<" "<<limit<<" "<<last<<" "
                <<x.over<<" "<<unsigned(x.m.witness_failure)<<" "<<unsigned(x.m.feedback_ok)
                <<" "<<unsigned(x.m.disagree)<<" "<<unsigned(x.m.illegal)<<" "
                <<unsigned(x.m.live)<<" "<<unsigned(x.power_switch);
            for(int a=0;a<2;a++) audit[a].report(x,a);
            std::cout<<"\n";
            return;
        }
    }
    throw std::logic_error("missing trigger");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
}
