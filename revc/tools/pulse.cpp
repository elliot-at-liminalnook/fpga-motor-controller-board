#include "../plant/range.hpp"
#include <iostream>
#include <iomanip>
#include <string>

using namespace bench;

void run(std::string name) {
    Range p;p.read(std::cin);
    Lab x;p.init(x,drive::Spec::DYNO);
    double angle,uneven;
    int cycles,coefficient,mode,fail,kind,offset,limit;
    if(!(std::cin>>angle>>cycles>>coefficient>>mode>>uneven>>fail>>kind>>offset>>limit)
        || cycles<=0 || coefficient<1 || coefficient>=(1<<24) || mode<0 || mode>31 ||
        std::abs(uneven)>.4 || fail<0 || kind<0 || kind>5 || offset<0 || offset>=1800 || limit<256 || limit>15360)
        throw std::logic_error("encoder fault");
    x.m.voltage_ticks=coefficient;
    x.m.method=mode;
    x.m.max_span=limit;
    x.preamble(3,angle*pi/180.);
    x.fault.delayed=p.delay>0;
    FixtureTrip trip;
    Input in;
    int first=-1,first_off=-1,detected=-1,last=-1,last_command=-1,n_watch=0;
    int blocked=-1,origin=fail*ticks_per_period+offset;
    bool noisy_while_off=false;
    double prev=0,speed=0,peak=0.,phase=0.,peak_q=0.,rms=0.,torque_impulse=0.;
    for(int k=0;k<(cycles+2)*ticks_per_period;++k) {
        if(first<0 && x.m.epoch==ticks_per_period-1) first=k;
        int at=k-first,j=at%ticks_per_period,period=at/ticks_per_period;
        in.writes=0;
        if(first>=0 && j==0) {
            prev=speed;
            double a,b;
            if(!(std::cin>>a>>b>>speed)) throw std::logic_error("command");
            in.amps[0]=p.word(a);in.amps[1]=p.word(b);in.writes=3;
        }
        if(first<0 && k==0) in.writes=3;
        double omega=prev+(speed-prev)*(j+.5)/ticks_per_period;
        x.motor[0].joint.w=omega;x.motor[1].joint.w=-omega;
        bool upset=kind && first>=0 && at>=origin;
        x.fault.stuck_rotor=upset && (kind==1 || kind==2);
        x.fault.stuck_joint=upset && kind==2;
        x.fault.stop=upset && kind==3;
        x.fault.invalid_position=upset && kind==4;
        x.fault.reverse_encoder=upset && kind==5;
        x.step(in);
        if(uneven && !x.fault.stuck_rotor) {
            auto& e=x.pcb.enc[0];
            double direction=x.fault.reverse_encoder?-1.:1.;
            double edges=direction*x.motor[0].theta()*(4096./(2.*pi))+.5;
            int pair=int(std::floor(edges*.5))*2;
            unsigned n=unsigned(pair+int(edges-pair>=1.+uneven))&4095u;
            e.ab=(n&3)^((n&3)>>1);e.index=n==0;
        }
        trip.update(x,p);
        if(first<0) continue;
        if(j!=x.m.epoch) throw std::logic_error("timing");
        if((x.m.pulse_bad&1) && detected<0) detected=at;
        if((x.m.watching&1) && at<origin) ++n_watch;
        if((x.m.disagree&1) && blocked<0) blocked=at;
        if((!(x.m.live&1) || !x.pcb.GRANTED || !(x.m.feedback_ok&1)) && first_off<0)
            first_off=at;
        if( (x.cmd&63u) ) last_command=at;
        if( (x.power_switch&63u) ) last=at;
        if(first_off>=0 && at>first_off+3 && ((x.cmd&63u) || (x.power_switch&63u)))
            noisy_while_off=true;
        peak=std::max(peak,x.mean[0].phase);
        if(upset || !kind) {
            phase=std::max(phase,x.mean[0].phase);
            peak_q=std::max(peak_q,std::max(std::abs(x.mean[0].hi),std::abs(x.mean[0].lo)));
            rms+=x.mean[0].squares;
            torque_impulse+=x.mean[0].torque*tick_s;
        }
        if(j==ticks_per_period-1 && period==cycles-1) {
            std::cout<<name<<" "<<origin<<" "<<first_off<<" "<<detected<<" "<<blocked<<" "<<last_command
                     <<" "<<last<<" "<<n_watch<<" "<<peak<<" "<<phase<<" "<<peak_q
                     <<" "<<std::sqrt(rms/(at+1-(kind?origin:0)))<<" "<<torque_impulse
                     <<" "<<unsigned(x.m.live)<<" "<<unsigned(x.m.pulse_bad)<<" "<<unsigned(x.m.disagree)
                     <<" "<<int(noisy_while_off)<<" "<<at+1<<"\n";
            return;
        }
    }
    throw std::logic_error("no frame");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
}
