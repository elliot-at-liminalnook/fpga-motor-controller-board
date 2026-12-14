// Run two speed-compensated axes, both current checks and the pulse
// watchdog together. Preserve every digital output for an exact comparison.
#include "../plant/witness.hpp"
#include <iostream>
#include <fstream>
#include <iomanip>
#include <array>
#include <string>
using namespace bench;

struct Trace {
    std::ofstream stream;
    explicit Trace(const char* path):stream(path,std::ios::binary|std::ios::trunc) {
        if(!stream) throw std::logic_error("trace creation");
    }
    void record(const Lab& x) {
        const auto& m=x.m;
        // Save exact actuator commands, diagnostic and veto signals. Pack
        // bit fields explicitly rather than relying on structure padding.
        std::array<uint32_t,10> row{
            uint32_t(m.pin_out),uint32_t(m.pin_out>>32),m.voltage_word,m.shift_word,
            unsigned(m.live)|(unsigned(m.feedback_ok)<<2)|(unsigned(m.lease)<<4)|
            (unsigned(m.watching)<<6)|(unsigned(m.pulse_bad)<<8)|(unsigned(m.witness_failure)<<10)|
            (unsigned(m.disagree)<<18)|(unsigned(m.pair_fault)<<20)|(unsigned(m.sample)<<21)|
            (unsigned(m.illegal)<<22)|(unsigned(m.index_error)<<24)|(unsigned(m.frame_error)<<26),
            uint32_t(m.diag),uint32_t(m.diag>>32)|(unsigned(m.rail)<<8)|
            (unsigned(m.excess)<<14)|(unsigned(m.epoch)<<20),
            unsigned(m.actual_a)|(unsigned(m.actual_b)<<16),m.pos,
            unsigned(x.cmd)|(unsigned(x.power_switch)<<12)
        };
        stream.write(reinterpret_cast<const char*>(row.data()),sizeof(row));
    }
};

void drive_axes(const std::string& name,Trace& trace) {
    Range p;p.read(std::cin);
    Lab x;p.init(x,drive::Spec::DYNO);
    double start_angle;
    std::string event;
    int frames,coefficient,origin;
    if(!(std::cin>>start_angle>>frames>>coefficient>>origin>>event) ||
       frames<=0 || coefficient<=0 || coefficient>=(1<<24) || origin<0 || origin>=frames*1800)
        throw std::logic_error("integration test");
    x.m.voltage_ticks=coefficient;
    x.m.method=19;
    x.m.max_span=6800;
    WitnessSensor second;
    second.prepare(x,p,12,500.,1.,0.,3,true);
    x.preamble(3,start_angle*pi/180.);
    FixtureTrip trip;
    Input in;
    int first=-1,a_down=-1,b_down=-1,last=0,alarm=-1,window=-1;
    unsigned seen=0;
    double speed=0,prev=0,peak=0,peak_b=0,qa=0,qb=0,high=0;
    for(int k=0;k<(frames+2)*ticks_per_period;k++) {
        if(first<0 && x.m.epoch==ticks_per_period-1) first=k;
        int at=k-first,j=at%ticks_per_period;
        in.writes=0;
        if(first>=0 && j==0) {
            double a,b;
            prev=speed;
            if(!(std::cin>>a>>b>>speed)) throw std::logic_error("integration command");
            in.amps[0]=p.word(a);in.amps[1]=p.word(b);
            in.writes=3;
        }
        if(first<0 && k==0) in.writes=3;
        bool active=first>=0 && at>=origin;
        double omega=prev+(speed-prev)*(j+.5)/ticks_per_period;
        x.motor[0].joint.w=omega;x.motor[1].joint.w=-omega;
        if(active) {
            if(event=="expire") in.writes&=2;
            if(event=="half" || event=="common")
                for(int i=0;i<3;++i) x.gain[i]=.5*p.shunt/.0005*p.probe_ratio;
            x.fault.stuck_rotor=event=="freeze";
            x.fault.stuck_joint=event=="freeze";
            x.fault.reverse_encoder=event=="reverse";
            x.fault.flip_current=event=="invert";
            x.fault.stop=event=="stop";
            x.fault.power=event=="power";
            x.fault.delayed=event=="delay";
            x.fault.swap_phases=event=="leads";
            x.fault.swap_pins=event=="pins";
        }
        x.step(in);
        second.update(x,active && event=="lost",active && event=="repeat",
                      active && event=="frozen_adc",active && event=="common",.5);
        trip.update(x,p);
        if(first<0) continue;
        if(j!=x.m.epoch) throw std::logic_error("lost frame");
        trace.record(x);
        seen|=x.m.live;
        if((seen&1) && !(x.m.live&1) && a_down<0) a_down=at;
        if((seen&2) && !(x.m.live&2) && b_down<0) b_down=at;
        if((x.m.witness_failure&15) && alarm<0) alarm=at;
        if((x.m.pulse_bad&1) && window<0) window=at;
        if((x.cmd&63u) || (x.power_switch&63u)) last=at;
        if(((x.m.witness_failure&15) || (x.m.pulse_bad&1)) && (x.cmd&63u))
            throw std::logic_error("veto lost");
        peak=std::max(peak,x.mean[0].phase);peak_b=std::max(peak_b,x.mean[1].phase);
        if(active) high=std::max(high,x.mean[0].phase);
        if(at>=(frames-15)*ticks_per_period) {
            qa+=x.mean[0].q;qb+=x.mean[1].q;
        }
        if(at+1==frames*ticks_per_period) {
            const double dt=15.*ticks_per_period;
            std::cout<<name<<" "<<at+1<<" "<<seen<<" "<<unsigned(x.m.live)<<" "<<a_down<<" "
                  <<b_down<<" "<<last<<" "<<alarm<<" "<<window<<" "<<unsigned(x.m.witness_failure)
                  <<" "<<unsigned(x.m.pulse_bad)<<" "<<peak<<" "<<peak_b<<" "<<high
                  <<" "<<qa/dt<<" "<<qb/dt<<"\n";
            return;
        }
    }
    throw std::logic_error("end of integration test");
}
int main(int argc,char** argv) {
    if(argc!=2) throw std::logic_error("trace path");
    Trace trace(argv[1]);
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {drive_axes(name,trace);std::cout.flush();}
    trace.stream.close();
    return trace.stream.fail()?1:0;
}
