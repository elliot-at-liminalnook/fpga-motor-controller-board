#include "movement.hpp"
#include "../plant/loadcell.hpp"

// Only the sensor acquisition routine sees plant variables. The control
// routine receives a completed sample, age, range and quality flags.
struct Tactile {
    strain::Channel sensor{};
    double amount=0.,limit=0.,threshold=0.,last=0.,peak=0.,extra=0.;
    int path=0,since=-1,first=-1,action=-1,latest=-1,failed=-1,loss=-1;
    bool failed_closed=false;
    void prepare(std::istream& in,const Range& p,const Job&) {
        double span,scalar,noise,bias,gain;
        int latency;
        if(!(in>>path>>amount>>limit>>threshold>>span>>scalar>>noise>>bias>>gain>>latency>>loss)
           || !(path>=0 && path<=2 && std::abs(amount)<=1. && limit>=0.
             && limit<=p.limit*p.gear*p.kt*p.eff && threshold>0. && gain>0. && loss>=-1))
            throw std::logic_error("unknown transducer");
        sensor.prepare(span,scalar,noise,latency);
        sensor.zero=bias;sensor.gain=gain;
    }
    void tick(const Articulation& y,int at) {
        const auto& body=y.body[0];
        // 0 is a no-signal comparison. 1 is in series with the gear.
        // 2 senses opposing contact at a massless distal instrument, after
        // all modeled output inertia. Gravity does not load that instrument.
        double torque=path==0 ? 0. : path==1 ? -body.link.coupling(body.rotor,body.output)
            : y.last_contact+y.delay_load;
        sensor.lost=loss>=0 && at>=loss;
        if(sensor.tick(torque)) {
            latest=at;last=sensor.indicated;
            peak=std::max(peak,std::abs(last));
            if(std::abs(last)>threshold && first<0) first=at;
        }
        if((at>25000 && latest<0) || (latest>=0 && at-latest>7500) || sensor.overload) {
            if(failed<0) failed=at;
            failed_closed=true;
        }
    }
    void adjust(servo::Target& ref,unsigned a,int at) {
        if(a) return;
        // Loss only disables the extra control term in this fixture.
        // A contact-dependent task must have a separate loss policy.
        if(failed_closed || latest<0 || std::abs(last)<=threshold) {extra=0.;return;}
        if(since<0) since=at;
        extra=std::clamp(amount*last,-limit,limit);
        if(extra!=0. && action<0) action=at;
        ref.load+=extra;
    }
    void report() {
        std::cout<<" "<<last<<" "<<peak<<" "<<first<<" "<<latest<<" "<<since<<" "<<action
                 <<" "<<extra<<" "<<failed<<" "<<sensor.delivered;
    }
};
int main() { return execute<Tactile>(); }
