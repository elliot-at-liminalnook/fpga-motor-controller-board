#pragma once
#include "../plant/articulation.hpp"
#include <iostream>
#include <iomanip>
using namespace bench;

struct Trace {
    double phase=0.,q=0.,d=0.,dc=0.,regen=0.,peak=0.,mechanical=0.;
    int ticks[3]{},start=-1,off=-1,last=-1,first_bad=-1;
    unsigned bad=0;
    void tick(Lab& x,int at,int a,int j) {
        auto& u=x.mean[a];
        phase=std::max(phase,u.phase);
        peak=std::max(peak,u.phase);
        q+=u.q;d+=u.d;dc+=u.dc;
        if(x.m.live&(1<<a)) {
            if(start<0) start=at;
        } else if(start>=0 && off<0) off=at;
        if((x.power_switch|x.bridge.moves.before)&(63<<(6*a))) last=at;
        for(unsigned k=0;k<3;k++) if(x.cmd&(1<<(6*a+3+k))) ++ticks[k];
        unsigned flags=((x.m.disagree>>a)&1u)|(((x.m.frame_error>>a)&1u)<<1)
            |(((x.m.illegal>>a)&1u)<<2)|(((x.m.index_error>>a)&1u)<<3)
            |(((x.m.witness_failure>>(4*a))&15u)<<4)
            |(((x.m.rail>>(3*a))&7u)<<8)|(((x.m.excess>>(3*a))&7u)<<11);
        if(flags && !bad) first_bad=at;
        bad|=flags;
        if(j==ticks_per_period-1) {
            regen+=std::max(0.,-dc*x.vbus*tick_s);
            dc=0.;
        }
    }
    void print(Lab& x,Articulation& y,const Range& p,const servo::Controller& c,int a,int n) {
        auto& m=y.body[a];auto& motor=x.motor[a];
        auto& e=motor.e;
        mechanical=std::max(mechanical,std::abs(m.error(0.)+(a?0.:y.released)));
        // Motor energy minus the mechanical work and field-energy change.
        double electrical=e.dc-e.electric_losses()-e.floating-motor.field()-e.shaft;
        std::cout<<" "<<c.q<<" "<<c.w<<" "<<c.amps<<" "<<int(c.saturated)
             <<" "<<p.physical(x.last_accepted[a])<<" "<<p.physical(x.sampled_q[a])
             <<" "<<q/n<<" "<<d/n<<" "<<phase<<" "<<peak
             <<" "<<m.rotor.q<<" "<<m.rotor.w<<" "<<m.output.q<<" "<<m.output.w
             <<" "<<-m.link.coupling(m.rotor,m.output)<<" "<<m.peak_link
             <<" "<<m.resistance<<" "<<m.transmission<<" "<<m.drive<<" "<<m.external
             <<" "<<m.stored()<<" "<<mechanical<<" "<<electrical<<" "<<y.motor_error[a]
             <<" "<<e.dc<<" "<<regen<<" "<<e.winding<<" "<<e.electric_losses()
             <<" "<<y.gear_loss[a]<<" "<<y.move_loss[a]
             <<" "<<start<<" "<<off<<" "<<last<<" "<<first_bad<<" "<<bad
             <<" "<<ticks[0]<<" "<<ticks[1]<<" "<<ticks[2];
        phase=0.;q=0.;d=0.;
        for(auto& h:ticks) h=0;
    }
};
template<class Instrument>
void run(const std::string& name) {
    Instrument extra;
    Range p;p.read(std::cin);
    Lab x;p.init(x,drive::Spec::DYNO);
    Articulation y;
    y.job.read(std::cin);
    const auto& job=y.job;
    extra.prepare(std::cin,p,job);
    servo::Controller servo[2];
    y.prepare(x,p,servo);
    WitnessSensor second;
    second.prepare(x,p,12,500.,1.,0.,3,true);
    x.preamble(3,0.);
    FixtureTrip trip;
    Input in;
    Trace trace[2];
    int first=-1,stop=-1;
    for(int k=0;k<(job.periods+2)*ticks_per_period;k++) {
        if(first<0 && x.m.epoch==ticks_per_period-1) first=k;
        int at=k-first, j=at%ticks_per_period, period=at/ticks_per_period;
        bool event=first>=0 && period>=job.event;
        in.writes=k==0 ? 3 : 0;
        // A fresh 2 kHz strobe is the only input that can renew this axis.
        if(first>=0 && j==0) {
            double t=period*50.e-6;
            for(unsigned a=0;a<2;a++) {
                in.load[a]=(a?-1.:1.)*job.gravity*job.transfer(t);
                if(period%10==0 && (a || !event || job.fault!="lost")) {
                    uint16_t word=uint16_t(x.m.pos>>(16*a));
                    auto ref=job.target(t,a);
                    extra.adjust(ref,a,at);
                    in.amps[a]=p.word(servo[a].update(word,ref));
                    in.writes|=1u<<a;
                }
            }
            y.delay_load=event && period<job.event+800 ? job.bump : 0.;
            x.fault.power=event && job.fault=="power";
            x.fault.stuck_rotor=event && job.fault=="rotor";
            x.fault.invalid_position=event && job.fault=="crc";
            x.fault.stop=event && job.fault=="stop";
            if(event && job.fault=="broken" && !y.body[0].link.broken) {
                auto& m=y.body[0];
                y.released=m.link.energy(m.rotor,m.output);
                m.link.broken=true;
            }
        }
        if(at==0 && first>=0) y.time=0.;
        x.step(in);
        y.encode(x,event);
        second.update(x,false,false,false,false,1.);
        trip.update(x,p);
        if(first<0) continue;
        extra.tick(y,at);
        if(j!=x.m.epoch) throw std::logic_error("lost phase");
        if(!x.pcb.GRANTED && stop<0) stop=at;
        for(int a=0;a<2;a++) trace[a].tick(x,at,a,j);
        if(j!=ticks_per_period-1 || ((period+1)%job.stride)) continue;
        std::cout<<name<<" "<<period+1<<" "<<unsigned(x.m.live)<<" "<<unsigned(x.m.lease)
            <<" "<<unsigned(x.m.feedback_ok)<<" "<<stop<<" "<<trip.onset
            <<" "<<y.hit<<" "<<y.peak_contact<<" "<<y.last_contact
            <<" "<<y.absorbed<<" "<<y.wall.stored(y.body[0].output.q)<<" "<<y.released;
        for(int a=0;a<2;a++) trace[a].print(x,y,p,servo[a],a,ticks_per_period*job.stride);
        extra.report();
        std::cout<<"\n";
        if(period+1==job.periods) {
            if(trace[0].start<0 || trace[1].start<0) throw std::logic_error("drive failed to start");
            return;
        }
    }
    throw std::logic_error("joint trial missing");
}
template<class Instrument>
int execute() {
    std::cout<<std::setprecision(13);
    std::string name;
    while(std::cin>>name) {run<Instrument>(name);std::cout.flush();}
    return 0;
}
