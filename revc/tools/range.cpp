#include "../plant/range.hpp"
#include <iomanip>
#include <iostream>
#include <string>
using namespace bench;
struct Collect {
    double q=0,d=0,peak=0,lo=1.e10,hi=-1.e10;
    drive::Energy start;
    void reset(const drive::Motor& m) {
        *this=Collect{}; start=m.e;
    }
    void add(const Lab& x,int a) {
        const auto& t=x.mean[a];
        q+=t.q;d+=t.d;peak=std::max(peak,t.phase);
        lo=std::min(lo,t.lo);hi=std::max(hi,t.hi);
    }
    void emit(const Lab& x,const Range& p,int a) const {
        const auto& m=x.motor[a];
        double angle=std::remainder(m.theta()*m.p.poles,drive::tau);
        double joint=angle_word(m.joint.q);
        unsigned feedback=(x.m.pos>>(16*a))&65535u;
        double deviation=std::remainder(double(feedback)-joint,65536.)*drive::tau/65536.;
        std::cout<<" "<<q/ticks_per_period<<" "<<d/ticks_per_period<<" "<<peak<<" "<<lo<<" "<<hi
            <<" "<<p.physical(x.sampled_q[a])<<" "<<p.physical(x.last_accepted[a])
            <<" "<<p.physical(word_amp(int16_t(a?x.m.actual_b:x.m.actual_a)))
            <<" "<<angle<<" "<<deviation<<" "<<(m.e.dc-start.dc)*20000.
            <<" "<<(m.e.winding-start.winding)*20000.;
    }
};
void run(std::string name) {
    Range p;
    p.read(std::cin);
    Lab x;
    p.init(x,drive::Spec::DYNO);
    double angle;
    int cycles;
    if(!(std::cin>>angle>>cycles) || cycles<=0) throw std::logic_error("scenario");
    x.preamble(3,angle*pi/180.);
    x.fault.delayed=p.delay>0;
    FixtureTrip trip;
    Input in;
    Collect item[2];
    int first=-1;
    double speed=0,previous=0;
    for(int k=0;k<(cycles+2)*ticks_per_period;k++) {
        if(first<0 && x.m.epoch==ticks_per_period-1) first=k;
        int j=(k-first)%ticks_per_period,period=(k-first)/ticks_per_period;
        in.writes=0;
        if(first>=0 && j==0) {
            previous=speed;
            double a,b;
            if(!(std::cin>>a>>b>>speed)) throw std::logic_error("command");
            in.amps[0]=p.word(a);in.amps[1]=p.word(b);
            in.writes=3;
            for(int n=0;n<2;n++) item[n].reset(x.motor[n]);
        }
        if(first<0 && k==0) in.writes=3;
        double omega=previous+(speed-previous)*(j+.5)/ticks_per_period;
        x.motor[0].joint.w=omega;x.motor[1].joint.w=-omega;
        x.step(in);
        trip.update(x,p);
        if(first<0) continue;
        if(j!=x.m.epoch) throw std::logic_error("phase");
        for(int a=0;a<2;a++) item[a].add(x,a);
        if(j==ticks_per_period-1) {
            std::cout<<name<<" "<<period<<" "<<unsigned(x.m.live)<<" "<<unsigned(x.pcb.GRANTED)
                <<" "<<x.over<<" "<<trip.onset<<" "<<unsigned(x.m.feedback_ok)
                <<" "<<unsigned(x.m.disagree)<<" "<<unsigned(x.m.excess);
            for(int a=0;a<2;a++) item[a].emit(x,p,a);
            std::cout<<"\n";
            if(period==cycles-1) return;
        }
    }
    throw std::logic_error("no frame");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
}
