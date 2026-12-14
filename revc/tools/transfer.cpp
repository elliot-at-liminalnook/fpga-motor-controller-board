#include "../plant/articulation.hpp"
#include "../plant/loadcell.hpp"
#include "../plant/transfer.hpp"
#include <iomanip>
#include <iostream>

using namespace bench;

struct InputSensor {
    support::Sample sample{};
    strain::Channel adc{};
    void tick(double value,int t) {
        if(adc.tick(value)) sample={adc.indicated,t,adc.overload};
    }
};
void trial(const std::string& name) {
    Range p;p.read(std::cin);
    Lab x;
    p.init(x,drive::Spec::DYNO);
    Articulation sim;
    auto& job=sim.job;
    job.read(std::cin);
    auto& m=sim.body[0];
    support::Control ctrl;
    double capacity,delay,engage,payload,after,seat_gain,tendon_gain;
    int at_fault,carry,contact,minimum;
    std::string fault;
    if(!(std::cin>>ctrl.mode>>ctrl.ramp>>ctrl.release>>capacity>>delay>>engage>>
          payload>>after>>seat_gain>>tendon_gain>>fault>>at_fault>>carry>>contact>>minimum)
        || !(ctrl.mode>=0 && ctrl.mode<=3 && ctrl.ramp>0 && ctrl.release>=0 &&
              capacity>0. && delay>=0. && engage>0. && payload>=0. && after>=0. && carry>=0 && minimum>=0 && minimum<=carry && contact>=-1 && contact<=1))
        throw std::logic_error("transfer parameters");
    servo::Controller servo[2];
    sim.prepare(x,p,servo);
    WitnessSensor check;
    check.prepare(x,p,12,500.,1.,0.,3,true);
    x.preamble(3);
    Input in;
    FixtureTrip trip;
    InputSensor seat,tendon;
    seat.adc.gain=seat_gain;tendon.adc.gain=tendon_gain;
    tendon.adc.seed=0x38d93907u;
    int boundary=-1,off=-1;
    double brake=capacity,pressure=0.,transmitted=0.,peak=0.,peak_open=0.,peak_speed=0.;
    double peak_held=0.,peak_i=0.,release_link=0.,release_seat=0.,released=0.,peak_w=0.;
    double target=0.,earliest_fail=0.,preload_peak=0.,correction=0.;
    bool started=false;
    int held_until=-1;
    for(int k=0;k<(job.periods+2)*ticks_per_period;k++) {
        if(boundary<0 && x.m.epoch==ticks_per_period-1) boundary=k;
        int at=k-boundary,j=at%ticks_per_period,period=at/ticks_per_period;
        in.writes=k==0?3:0;
        bool event=boundary>=0 && at>=at_fault;
        if(boundary>=0) {
            x.fault.power=event && (fault=="power" || (fault=="lost_power" && at>=at_fault+360000));
            if(event && fault=="break" && !m.link.broken) {
                released=m.link.energy(m.rotor,m.output);
                m.link.broken=true;
            }
            if(x.m.live&1) started=true;
            if(started && !(x.m.live&1) && off<0) off=at;
            if(j==0) {
                // The controller has no direct access to physical output,
                // gravity, initial clearance, or actual holding capacity.
                int count=servo::Controller::delta(uint16_t(x.m.pos),0);
                bool prior=brake>0. && ctrl.opened<0;
                ctrl.inspect(at,x.pcb.GRANTED && (x.m.live&1),x.m.feedback_ok&1,
                             prior,std::abs(count)>1,seat.sample,tendon.sample);
            }
            bool closed=contact>0 || (contact==0 && brake>=capacity);
            bool coast_delay=ctrl.carrying(at,x.pcb.GRANTED,x.m.live&1,x.m.feedback_ok&1,
                                           closed,minimum,carry);
            if(j==0 && !(period%10)) {
                servo::Target command;
                target=ctrl.update(at,seat.sample,tendon.sample);
                // Only loss of the supplementary load sensors can use
                // a bounded, previously established gravity reference.
                // A stop, lost drive grant or expired hold always wins.
                // A broken closure indication is injected after the
                // supplementary measurements disappear. Require the
                // minimum closing interval even if the contact lies.
                bool keep=coast_delay && at-ctrl.abort+18000<=carry;
                if(keep) {target=ctrl.reference;held_until=at;}
                command.load=target;
                double current=servo[0].update(uint16_t(x.m.pos),command);
                in.amps[0]=ctrl.latch && !keep?0.:p.word(current);
                in.writes=3;
            }
            // Mechanical fixture. An immediate direct permission loss
            // cancels a pending opening independently of control software.
            if((!x.pcb.GRANTED || !(x.m.live&1)) && at>=ctrl.start) ctrl.stop(at,1);
            if(ctrl.ready && ctrl.opened<0 && at>=ctrl.asked+ctrl.release) {
                ctrl.opened=at;
                release_link=transmitted;
                release_seat=pressure;
            }
            double scale=1.;
            if(ctrl.opened>=0) {
                scale=ctrl.abort<0 ? 0. :
                    std::clamp(((at-ctrl.abort)*tick_s-delay)/engage,0.,1.);
            }
            brake=capacity*scale;
            in.load[0]=event && fault=="payload" ? after : payload;
            in.load[1]=0.;
        }
        // Both virtual outputs share the fixture command. B has no load
        // and receives a fresh zero command throughout.
        job.drag=brake;
        x.step(in);
        sim.encode(x,false);
        check.update(x,false,false,false,false,1.);
        trip.update(x,p);
        if(boundary<0) continue;
        transmitted=-m.link.coupling(m.rotor,m.output);
        double unbalanced=in.load[0]*std::cos(m.output.q)-transmitted;
        pressure=m.output.w!=0.?-std::copysign(brake,m.output.w):std::clamp(unbalanced,-brake,brake);
        seat.adc.lost=tendon.adc.lost=event && (fault=="lost" || fault=="lost_power");
        double read_seat=event && (fault=="seat_zero" || fault=="collusion")?0.:pressure;
        double read_link=event && (fault=="link_high" || fault=="collusion")?ctrl.goal:transmitted;
        seat.tick(read_seat,at);tendon.tick(read_link,at);
        peak=std::max(peak,std::abs(m.output.q));
        peak_speed=std::max(peak_speed,std::abs(m.output.w));
        peak_i=std::max(peak_i,x.mean[0].phase);
        peak_w=std::max(peak_w,std::abs(m.rotor.w));
        if(ctrl.opened<0) {
            preload_peak=std::max(preload_peak,std::abs(transmitted));
            peak_held=std::max(peak_held,std::abs(m.output.q));
        } else if(!event) peak_open=std::max(peak_open,std::abs(m.output.q));
        if(event && at==at_fault) earliest_fail=m.output.q;
        if(event) correction=std::max(correction,std::abs(m.output.q-earliest_fail));
        if(j!=ticks_per_period-1 || (period+1)%job.stride) continue;
        auto& motor=x.motor[0];auto& e=motor.e;
        std::cout<<name<<" "<<period+1<<" "<<int(x.m.live)<<" "<<int(x.m.disagree)
            <<" "<<int(x.m.witness_failure)<<" "<<trip.onset<<" "<<off<<" "<<ctrl.err
            <<" "<<ctrl.asked<<" "<<ctrl.opened<<" "<<ctrl.abort<<" "<<ctrl.goal
            <<" "<<target<<" "<<p.physical(x.last_accepted[0])<<" "<<x.mean[0].q
            <<" "<<peak_i<<" "<<brake<<" "<<transmitted<<" "<<pressure
            <<" "<<seat.sample.Nm<<" "<<tendon.sample.Nm<<" "<<ctrl.healthy
            <<" "<<release_link<<" "<<release_seat<<" "<<m.peak_link<<" "<<preload_peak
            <<" "<<m.rotor.q<<" "<<m.rotor.w<<" "<<m.output.q<<" "<<m.output.w
            <<" "<<peak<<" "<<peak_open<<" "<<peak_held<<" "<<peak_w<<" "<<peak_speed
            <<" "<<correction<<" "<<m.error(0.)+released<<" "<<sim.motor_error[0]
            <<" "<<e.dc-e.electric_losses()-e.floating-motor.field()-e.shaft
            <<" "<<e.dc<<" "<<e.winding<<" "<<sim.move_loss[0]<<" "<<released<<" "<<held_until<<"\n";
        if(period+1==job.periods) {
            if(!started) throw std::logic_error("unarmed drive");
            return;
        }
    }
    throw std::logic_error("transfer trace absent");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {trial(name);std::cout.flush();}
}
