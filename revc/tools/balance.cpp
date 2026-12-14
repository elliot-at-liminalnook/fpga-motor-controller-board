// Power entering each six-switch bridge vs the value inferred from only
// the measured phase currents and duty. No knowledge of torque or position
// is used by the estimator. An upstream meter would also see its capacitor.
#include "../plant/witness.hpp"
#include <iostream>
#include <iomanip>
#include <string>
using namespace bench;

struct Charge {
    double dc[2]{},phase[6]{};
    int hi[6]{},open[6]{};
    int ticks=0;
    void count(const Lab& x) {
        for(int a=0;a<2;++a) {
            dc[a]+=x.mean[a].dc;
            for(int k=0;k<3;++k) {
                int h=3*a+k;
                phase[h]+=x.phase[h];
                unsigned gate=(x.cmd>>(6*a+k))&9;
                hi[h]+=gate==8;
                open[h]+=gate==0;
            }
        }
        ++ticks;
    }
    void report(const Lab& x,const Range& p,int a) const {
        if(ticks!=ticks_per_period) throw std::logic_error("window size");
        // Stars without a neutral wire cannot carry zero-sequence current.
        // Remove the average before the dot product with duty ratio.
        double average=0.,reading[3];
        for(int k=0;k<3;++k) {
            reading[k]=p.physical(x.last_sensor[3*a+k]);
            average+=reading[k]/3.;
        }
        double estimate=0.,check=0.,amplitude=0.,missing=0.,closed=0.;
        for(int k=0;k<3;++k) {
            int h=3*a+k;
            double i=reading[k]-average,real=phase[h]/ticks;
            // During dead time approximate the return path by current sign.
            estimate+=i*(hi[h]+(i<0.?open[h]:0));
            closed+=i*hi[h];
            check+=real*(hi[h]+(real<0.?open[h]:0));
            amplitude=std::max(amplitude,std::abs(i));
            missing=std::max(missing,std::abs(real-i));
        }
        std::cout<<" "<<dc[a]/ticks<<" "<<estimate/ticks<<" "<<check/ticks
                 <<" "<<amplitude<<" "<<missing<<" "<<closed/ticks;
    }
};

void run(std::string name) {
    Range p;p.read(std::cin);
    double angle,w1,w2,i1,i2,scale_a,scale_b;
    int cycles,coefficient,origin,shape;
    if(!(std::cin>>angle>>cycles>>coefficient>>w1>>w2>>i1>>i2>>scale_a>>scale_b>>origin>>shape)
        || cycles<=origin || origin<60 || scale_a<=0. || scale_b<=0. ||
           coefficient<=0 || coefficient>=(1<<24) || shape<0 || shape>1)
        throw std::logic_error("meter experiment");
    Lab x;p.init(x,drive::Spec::DYNO);
    x.m.voltage_ticks=coefficient;x.m.method=19;x.m.max_span=6800;
    WitnessSensor second;
    second.prepare(x,p,12,500.,1.,0.,3,true);
    x.preamble(3,angle*pi/180.);
    FixtureTrip trip;
    Input in;
    Charge sum,last;
    int first=-1,windows=0;
    for(int k=0;k<(cycles+2)*ticks_per_period;k++) {
        if(first<0 && x.m.epoch==ticks_per_period-1) first=k;
        int at=k-first,j=at%ticks_per_period,frame=at/ticks_per_period;
        in.writes=0;
        if(first<0 && k==0) in.writes=3;
        if(first>=0 && j==0) {
            double f=std::clamp((frame-8.)/55.,0.,1.);
            if(shape==1 && frame>=origin)
                f=1.-2.*std::clamp((frame-origin+1.)/42.,0.,1.);
            in.amps[0]=p.word(i1*f);in.amps[1]=p.word(i2*f);
            in.writes=3;
            if(frame==origin)
                for(int h=0;h<6;++h) x.gain[h]*=h<3 ? scale_a : scale_b;
        }
        double ramp=std::clamp((at/1800.-17.)/75.,0.,1.);
        x.motor[0].joint.w=w1*ramp;
        x.motor[1].joint.w=w2*ramp;
        x.step(in);
        // Apply the same gain error to both current paths. Change each
        // secondary channel just before its analog model. Restore the
        // true current before any plant, trip or meter update.
        bool fault=first>=0 && frame>=origin;
        double true_phase[6];
        for(int h=0;h<6;++h) {
            true_phase[h]=x.phase[h];
            if(fault) x.phase[h]*=h<3 ? scale_a : scale_b;
        }
        second.update(x,false,false,false,false,1.);
        for(int h=0;h<6;++h) x.phase[h]=true_phase[h];
        trip.update(x,p);
        if(first<0) continue;
        if(j!=x.m.epoch) throw std::logic_error("window drift");
        // The effective control sample is centered near tick 665. Average
        // the same length interval around that point on the DC side.
        if(j==1565) {
            last=sum;
            sum=Charge{};
        }
        sum.count(x);
        if(x.m.sample) {
            if(j!=1680) throw std::logic_error("changed observation time");
            if(frame>=1) {
                std::cout<<name<<" "<<frame<<" "<<unsigned(x.m.live)<<" "
                         <<unsigned(x.m.witness_failure);
                for(int a=0;a<2;a++) last.report(x,p,a);
                std::cout<<"\n";
                ++windows;
            }
        }
        if(frame==cycles-1 && j==1799) {
            if(windows!=cycles-1) throw std::logic_error("window count");
            return;
        }
    }
    throw std::logic_error("no comparison");
}
int main() {
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
}
