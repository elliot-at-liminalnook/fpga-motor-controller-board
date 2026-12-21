#include "dynamometer.hpp"
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <vector>
namespace {
using namespace dyno;
struct Study {
    int lead=0,settle=0,test=0,trace=0;
    double before=0.,request=0.,sine=0.,frequency=0.;
    double command(int t) const {
        if(t<lead)return before;
        return request+sine*std::sin(tau*frequency*tick*(t-lead));
    }
};
struct Score {
    unsigned count=0,limited=0;
    double maxbalance=0.,sse=0.,min_q=1e6,max_q=-1e6,peak=0.,max_u=0.;
    double rms_sq=0.,worst_short=0.,sliding=0.,minimum=1.e9,maximum=-1.e9;
    int index=-1,good_after=-1;
    double block[20]={};
    Work total;
    C observed={},demod={};
    void add(const Work &x,const EFrame &in,const Study &a,int t) {
        C qu=x.amp_s/tick;
        const double q=qu.real(),delta=q-a.request;
        maxbalance=std::max(maxbalance,std::abs(x.balance()));
        peak=std::max(peak,x.peak_A);
        if(t<a.lead) return;
        minimum=std::min(q,minimum);
        maximum=std::max(q,maximum);
        if((a.request-a.before)*(q-a.before)>=.9*std::pow(a.request-a.before,2) && index<0)
            index=t-a.lead;
        if(std::abs(delta)>.02*std::abs(a.request-a.before)) good_after=t-a.lead+1;
        if(t<a.lead+a.settle) return;
        total.add(x);
        sse+=delta*delta;
        rms_sq+=q*q;
        maximum=std::max(q,maximum);
        max_q=std::max(q,max_q);
        min_q=std::min(q,min_q);
        max_u=std::max(max_u,std::abs(qu.imag()));
        observed+=C(in.current.x,in.current.y);
        if(a.frequency>0) demod+=q*rot(-tau*a.frequency*tick*(t-a.lead));
        sliding+=delta-block[count%20];
        block[count%20]=delta;
        ++count;
        if(count>=20) worst_short=std::max(worst_short,std::abs(sliding)/20);
    }
    void report(const Rotor &r,const Readout &ctrl,const Study &a,unsigned faults) const {
        unsigned long reads=0,holds=0;
        for(auto &b:r.sensor){reads+=b.read;holds+=b.held;}
        double n=count?count:1,period=n*tick;
        C mean=total.amp_s/period;
        double rms=std::sqrt(std::max(0.,rms_sq/n-std::pow(mean.real(),2)));
        std::cout<<faults<<' '<<count<<' '<<limited<<' '<<
          (reads?double(holds)/reads:0.)<<' '<<ctrl.p.spare()*1.e6<<' '<<tick*ctrl.p.age()*1.e6<<' '
          <<peak<<' '<<maxbalance<<' '<<index<<' '<<good_after<<' '<<minimum<<' '<<maximum;
        if(!faults) {
            need(count==unsigned(a.test) && maxbalance<1.e-9 && total.sum_i2_s>=-1e-10,
                "incomplete or implausible work");
            C gain=demod*2.*j/(n*(a.sine?a.sine:1.));
            std::cout<<' '<<mean.real()<<' '<<mean.imag()<<' '
                  <<observed.real()/n<<' '<<observed.imag()/n<<' '
                  <<rms<<' '<<worst_short<<' '<<max_q<<' '<<min_q<<' '<<max_u<<' '
                  <<total.peak_A<<' '<<total.sum_i2_s/period<<' '<<total.copper_J/period<<' '
                  <<total.electrical_J/period<<' '<<gain.real()<<' '<<gain.imag();
        }
        std::cout<<'\n';
    }
};
void row(const Study &a,const Work &x,const EFrame &in,const EAction &out,int k,C end) {
    std::cout<<"T "<<k<<' '<<a.command(k)<<' '<<in.current.x<<' '<<in.current.y<<' '
              <<x.amp_s.real()/tick<<' '<<x.amp_s.imag()/tick<<' '<<x.peak_A<<' '
              <<x.sum_i2_s/tick<<' '<<out.volts.x<<' '<<out.volts.y<<' '<<out.limited<<' '
              <<end.real()<<' '<<end.imag();
    for(unsigned s=0;s<out.valid;++s) for(int k2=0;k2<3;++k2)
        std::cout<<' '<<out.width[s][k2];
    std::cout<<'\n';
}
void evaluate(const Case &c,const Study &a) {
    Readout ctrl(c);
    Rotor r(c);
    Buffer history[3];
    Score stats;
    unsigned fault=0;
    for(int t=0;t<a.lead+a.settle+a.test;++t) {
        auto &b=history[t%3];
        // Start on a fixture already at speed with two feed-forward frames
        // at zero current. No ADC history can be inferred during this interval.
        if(t<2)fault=ctrl.update(t,0,b.command);
        else fault=ctrl.update(t,a.command(t),b.command,&history[(t-2)%3],&history[(t-1)%3]);
        if(fault)break;
        stats.limited+=b.command.limited;
        auto x=r.run(t,b);
        if(a.trace) row(a,x,ctrl.frame,b.command,t,r.plant.current);
        stats.add(x,ctrl.frame,a,t);
    }
    stats.report(r,ctrl,a,fault);
}
void array_read(Phases &v) {for(double &x:v)std::cin>>x;}
}
int main(){
    std::cout<<std::setprecision(13);
    Case c{};
    Study a{};
    int method;
    while(std::cin>>c.motor.R>>c.motor.L>>c.motor.K>>c.motor.pairs) {
        auto &p=c.sensor;
        auto &adc=c.adc;
        std::cin>>c.bus>>c.speed>>c.initial
                >>p.lead>>p.filter>>p.amplifier>>p.hold>>p.rearm>>p.even_A>>p.odd_A>>p.settle
                >>adc.full>>adc.white>>adc.curve>>adc.rail>>adc.state;
        array_read(adc.bias);array_read(adc.gain);
        std::cin>>c.n>>c.m>>method>>c.offset>>c.scheduled>>c.compensate
                >>c.configured.R>>c.configured.L>>c.configured.K>>c.configured.pairs
                >>c.kp_hz>>c.limit>>c.v_gain>>c.carriers>>c.mode
                >>c.angle_err>>c.speed_err>>c.mechanical_counts;
        array_read(c.rise);array_read(c.fall);
        std::cin>>a.lead>>a.settle>>a.test>>a.trace>>a.before>>a.request>>a.sine>>a.frequency;
        if(!std::cin || method<0 || method>2 || a.lead<2 || a.settle<0 || a.test<20)
            return EXIT_FAILURE;
        c.method=Method(method);
        evaluate(c,a);
    }
    return std::cin.eof()?EXIT_SUCCESS:EXIT_FAILURE;
}
