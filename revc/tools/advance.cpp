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
    double angle,uneven;
    int cycles,coefficient,mode,fail,kind;
    if(!(std::cin>>angle>>cycles>>coefficient>>mode>>uneven>>fail>>kind) ||
       cycles<=0 || coefficient<1 || coefficient>=1<<24 || mode<0 || mode>31 ||
       std::abs(uneven)>.4 || fail<0 || kind<0 || kind>5 || (kind && uneven))
        throw std::logic_error("scenario");
    x.m.voltage_ticks=coefficient;
    x.m.method=mode;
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
        if(first>=0 && period>=fail) {
            x.fault.stuck_rotor=kind==1 || kind==2;
            x.fault.stuck_joint=kind==2;
            x.fault.stop=kind==3;
            x.fault.invalid_position=kind==4;
            x.fault.reverse_encoder=kind==5;
        }
        x.step(in);
        if(uneven) {
            // One channel has alternating long/short encoder intervals.
            // Keep 4096 steps/rev and the independent output word intact.
            auto& e=x.pcb.enc[0];
            double edges=x.motor[0].theta()*(4096./(2.*pi))+.5;
            int pair=int(std::floor(edges*.5))*2;
            unsigned n=unsigned(pair+int(edges-pair>=1.+uneven))&4095u;
            e.ab=(n&3)^((n&3)>>1);e.index=n==0;
        }
        trip.update(x,p);
        if(first<0) continue;
        if(j!=x.m.epoch) throw std::logic_error("phase");
        for(int a=0;a<2;a++) item[a].add(x,a);
        if(j==ticks_per_period-1) {
            std::cout<<name<<" "<<period<<" "<<unsigned(x.m.live)<<" "<<unsigned(x.pcb.GRANTED)
                <<" "<<x.over<<" "<<trip.onset<<" "<<unsigned(x.m.feedback_ok)
                <<" "<<unsigned(x.m.disagree)<<" "<<unsigned(x.m.excess);
            for(int a=0;a<2;a++) item[a].emit(x,p,a);
            for(int a=0;a<2;a++) {
                std::cout<<" "<<int16_t(x.m.voltage_word>>(16*a))
                         <<" "<<int16_t(x.m.shift_word>>(16*a));
            }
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
