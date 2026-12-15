// An executed controller drives the switching plant. All ADCs, clocks,
// encoder events, digital permissions and trip circuitry are modeled.
#include "execute.hpp"
#include "../plant/motor.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <iomanip>
using namespace drive;

constexpr int ticks=8400;
constexpr double tick=1./168e6;
constexpr double frame_s=ticks*tick;
constexpr unsigned blank=10; // 59.52 ns at this test clock
constexpr double codes=1638.4; // +/- span uses 80 percent of ADC input
static void require(bool flag,const char* msg) {
    if(!flag)throw std::logic_error(msg);
}
struct Controller {
    Settings cfg{};
    Measurements in{};
    History hist{};
    Result next{};
    double oriented=0.;
    unsigned seq=0;
    unsigned pending[3]{};
    unsigned instructions=0;
    int bad=-1;
    bool analog=false;
    double bias=0.;
    int shift=0,feed=1;
    double gain=1.,tau=150.e-9,noise=0.,distort=0.;
    uint32_t state=89431u;
    double random() {
        state^=state<<13;state^=state>>17;state^=state<<5;
        return state*(2./4294967296.)-1.;
    }
};
struct Circuit;
struct Coupling {
    virtual ~Coupling()=default;
    virtual bool imposed() const=0;
    virtual void prepared(Circuit&)=0;
    virtual void motion(Circuit&,double)=0;
    virtual void pulse(unsigned,int)=0;
    virtual void convert(Circuit&,unsigned) {}
    virtual void sample(Circuit&,unsigned)=0;
    virtual void begin(Circuit&,int)=0;
    virtual bool report(Circuit&,int,double,double)=0;
};
struct Circuit {
    Coupling* coupling=nullptr;
    std::string name,test;
    Motor motor;
    Controller ctrl;
    unsigned carrier=0;
    double voltage=0.,span=0.,limit=0.,speed=0.,request=0.,prop=0.,strength=0.;
    int frames=0,origin=0,oversample=0,take=0;
    int active=0;
    unsigned gate=0;
    double hold[5]{},elapsed_above=0.;
    // Model a hardware capture counter at 168 MHz. Timestamp the crossing
    // using the same rotor seen by the angle latch. The peripheral and its
    // data transfer are unverified. A missing edge ages the previous record.
    int previous=0,direction=0,counted=0;
    unsigned times[5]{};
    void crossing(double before,double after,int frame,double at,double duration) {
        if(broken && test=="freeze")return;
        const double scale=4096./tau;
        int n=int(std::lround(after*scale));
        if(previous==n)return;
        int dir=n>previous ? 1 : -1;
        require(n==previous+dir && before!=after,"missed encoder pulse");
        double fraction=((previous+.5*dir)/scale-before)/(after-before);
        require(fraction> -1e-6 && fraction<1.000001,"encoder phase");
        if(direction!=dir)counted=0;
        direction=dir;
        if(counted>=5) {
            for(int k=0;k<4;k++)times[k]=times[k+1];
            --counted;
        }
        times[counted++]=ticks*frame+std::lround((at+fraction*duration)/tick);
        // A captured transition can only be visible on or after its edge.
        if(coupling)coupling->pulse(ticks*frame+
            unsigned(std::ceil((at+fraction*duration)/tick-1.e-8)),n);
        previous=n;
    }
    bool broken=false;
    void initialize(Cortex& chip) {
        Spec& m=motor.p;
        auto& c=ctrl;
        auto& s=c.cfg;
        double L_uH,nF,initial,lag_ns,delay_ns;
        if(!(std::cin>>test>>frames>>origin>>carrier>>s.n>>c.shift>>oversample>>voltage
           >>m.R>>L_uH>>m.Kt>>m.gear>>m.efficiency>>m.inertia>>m.wire_R>>m.shunt_R
           >>m.switch_R>>nF>>m.diode_V>>delay_ns>>span>>limit>>speed>>request
           >>strength>>initial>>lag_ns>>c.noise>>c.distort>>c.bias>>c.gain>>c.feed))
           throw std::logic_error("inputs");
        for(auto& mean:s.zero) {
            if(!(std::cin>>mean))throw std::logic_error("zero readout");
            mean*=s.n;
        }
        m.L=L_uH*1.e-6;m.pole_C=nF*1.e-9;m.mode=Spec::DYNO;
        m.check();
        require((carrier==3 || carrier==5) && s.n>=3 && s.n<=20 &&
                ticks%(4*s.n)==0 && c.shift>0 && c.shift<3000 &&
                c.shift%4==0 && oversample>0 && oversample<=8 &&
                origin>=80 && origin<frames && frames<=3500 &&
                voltage>10. && span>0 && limit<span && lag_ns>0 &&
                c.gain>0 && std::abs(request)<=limit,"invalid model");
        c.tau=lag_ns*1.e-9;
        prop=delay_ns*1.e-9;
        s.span=span;s.units=span/(codes*s.n);
        motor.joint.q=initial*tau/(360.*m.poles*m.gear);
        previous=std::lround(motor.theta()*4096./tau);
        s.half=ticks/(2*carrier);
        s.timer=c.feed==2;
        s.inverse_bus=1./voltage;s.cap_A=limit;
        double r=m.R+m.wire_R+m.shunt_R+m.switch_R;
        s.kp=strength*r/std::expm1(frame_s*r/m.L);
        s.ki=strength*r;
        s.ff_V=c.feed ? (m.Kt/1.5)*tau/(4.*65536.*m.poles*frame_s):0.;
        s.predict=c.feed ? (.25*(1.+c.shift/double(ticks)+c.tau/frame_s)):0.;
        for(unsigned j=0;j<4096;j++)
            s.sine[j]=std::lround(std::sin(j*tau/4096.)*32767.);
        for(auto& row:c.in.raw)for(auto& item:row)item=2048;
        for(auto& v:c.pending)v=s.half/2;
        chip.setup(s);
        gate=56;
    }
    struct Stats {
        double q=0.,d=0.,q2=0.,dc=0.,peak=0.;
        unsigned conversions=0;
    };
    // Events from switch, encoder and ADC timers. All times are per frame.
    enum Type {OPEN,CLOSE,POSITION,READ};
    struct Event {
        double t;
        Type type;
        unsigned word;
        bool operator<(const Event& b) const {return t==b.t ? type<b.type : t<b.t;}
    };
    std::vector<Event> schedule() const {
        const auto& c=ctrl;
        std::vector<Event> events;
        events.reserve(84);
        if(active) {
            for(unsigned j=0;j<carrier;j++)
                for(unsigned k=0;k<3;k++) {
                    unsigned start=2*c.cfg.half*j;
                    unsigned end=start+2*c.cfg.half;
                    unsigned t=c.pending[k];
                    require(t>blank+8 && t+blank+8<c.cfg.half,"unsafe count");
                    events.push_back({(start+t)*tick+prop,OPEN,8u<<k});
                    events.push_back({(start+t+blank)*tick+prop,CLOSE,1u<<k});
                    events.push_back({(end-t)*tick+prop,OPEN,1u<<k});
                    events.push_back({(end-t+blank)*tick+prop,CLOSE,8u<<k});
                }
        }
        events.push_back({(ticks/2-c.shift)*tick-c.tau,POSITION,0});
        // The ADC event marks the end of tracking, before quantization.
        // Round to a common clock edge at 42 MHz. Incomplete startup
        // positions contain zero-current samples from the quiet preamble.
        for(unsigned k=0;k<c.cfg.n;k++) {
            int at=4*int(std::lround((k+.5)*ticks/(4.*c.cfg.n)))-c.shift;
            if(at<0)at+=ticks;
            events.push_back({at*tick,READ,k});
        }
        std::sort(events.begin(),events.end());
        require(events.front().t>=0 && events.back().t<frame_s,"events outside window");
        return events;
    }
    void evolve(double duration,double local,int frame,Stats& stats) {
        if(duration<1.e-15)return;
        const auto& c=ctrl;
        Triple old=motor.i;
        double r=std::clamp((frame+(local+.5*duration)/frame_s-27.)/60.,0.,1.);
        if(test=="reversal" && frame>=origin)
            r=1.-2.*std::clamp((frame+(local+.5*duration)/frame_s-origin)/120.,0.,1.);
        if(!coupling || coupling->imposed())motor.joint.w=speed*r;
        double prior=motor.theta();
        motor.step(gate,voltage,0.,duration);
        if(coupling)coupling->motion(*this,duration);
        if(ctrl.feed==2)crossing(prior,motor.theta(),frame,local,duration);
        for(int k=0;k<5;k++) {
            int j=k%3;
            double tc=k<3 ? c.tau:500.e-9;
            double a=-std::expm1(-duration/tc);
            hold[k]+=(old[j]-hold[k])*a+
                      (motor.i[j]-old[j])*(1.-a*tc/duration);
        }
        double f=duration/frame_s;
        stats.q+=f*motor.iq;stats.d+=f*motor.id;
        stats.q2+=f*motor.iq*motor.iq;
        stats.dc+=f*motor.dc_A;
        stats.peak=std::max(stats.peak,maxabs(motor.i));
        if(maxabs(motor.i)>=.9*span)elapsed_above+=duration;
        else elapsed_above=0.;
        if(elapsed_above>=333.333333e-9) {
            ctrl.analog=true;
            gate=0;
        }
    }
    void measure(unsigned sample_index,int frame,Cortex& cpu,Stats& stats) {
        auto& c=ctrl;
        auto& in=c.in;
        for(int k=0;k<5;k++) {
            double scale=k<3 ? c.gain:1.;
            if(broken && ((test=="half" && k<3) || test=="common"))scale*=.5;
            if(broken && test=="invert" && k<3)scale*=-1.;
            double x=hold[k]*scale*codes/span;
            if(k<3)x+=c.distort*std::sin(.025*x);
            double raw=2048.+x+c.noise*c.random()+(!k?c.bias:0.);
            in.raw[sample_index][k]=std::clamp(std::lround(raw),0l,4095l);
        }
        if(coupling)coupling->convert(*this,sample_index);
        ++stats.conversions;
        if(sample_index+1!=c.cfg.n)return;
        in.angle=unsigned(std::lround(c.oriented))&65535;
        in.timed_span=2147483647;in.age=0;
        if(c.feed==2) {
            in.timed_span=0;
            if(counted==5) {
                unsigned current=ticks*frame+
                    4*std::lround((sample_index+.5)*ticks/(4.*c.cfg.n))-c.shift;
                require(current>=times[4],"capture order");
                in.age=current-times[4];
                in.timed_span=direction*int(times[4]-times[0]);
            }
        }
        in.sequence=++c.seq;
        in.ready=31;
        in.enable=!c.analog;
        if(broken && test=="repeat")--in.sequence;
        if(broken && test=="lost")in.ready=15;
        if(broken && test=="disable")in.enable=0;
        if(broken && test=="rail")in.raw[1][2]=4095;
        double ramp=std::clamp((frame-8.)/55.,0.,1.);
        if(test=="flip" && frame>=origin)
            ramp=1.-2.*std::clamp((frame-origin+1.)/50.,0.,1.);
        if(test=="step")ramp=frame>=origin;
        in.request_uA=std::lround(1.e6*ramp*request);
        if(coupling)coupling->sample(*this,ticks*frame+
            4*std::lround((sample_index+.5)*ticks/(4.*c.cfg.n))-c.shift);
        c.instructions=cpu.compare(c.cfg,in,c.hist,c.next);
        if(c.next.stop && c.bad<0)c.bad=frame;
    }
    void run(Cortex& cpu) {
        initialize(cpu);
        if(coupling) {coupling->prepared(*this);cpu.setup(ctrl.cfg);}
        const double dt=frame_s/(1800.*oversample);
        for(int j=0;j<frames;j++) {
            Stats stats;
            active=ctrl.bad<0 && !ctrl.analog;
            broken=j>=origin;
            if(coupling)coupling->begin(*this,j);
            if(!active)gate=0;
            else require(gate==56,"missing high switch");
            auto events=schedule();
            double start=0.;
            unsigned edge=0;
            for(int sub=1;sub<=1800*oversample;sub++) {
                double finish=sub*dt;
                while(edge<events.size() && events[edge].t<=finish+1e-16) {
                    auto e=events[edge++];
                    evolve(e.t-start,start,j,stats);
                    start=e.t;
                    if(e.type==OPEN)gate&=~e.word;
                    else if(e.type==CLOSE && !ctrl.analog)gate|=e.word;
                    else if(e.type==POSITION) {
                        int count=std::lround(motor.theta()*4096./tau);
                        if(!(broken && test=="freeze"))
                            ctrl.oriented=(unsigned(count)*7u*16u)&65535u;
                    } else if(e.type==READ)measure(e.word,j,cpu,stats);
                }
                evolve(finish-start,start,j,stats);
                start=finish;
            }
            require(edge==events.size() && stats.conversions==ctrl.cfg.n,"lost event");
            for(int k=0;k<3;k++)ctrl.pending[k]=ctrl.next.pulse[k];
            if(coupling && coupling->report(*this,j,stats.q,stats.peak))continue;
            std::cout<<name<<" "<<j<<" "<<stats.q<<" "<<stats.d<<" "<<stats.q2
                     <<" "<<stats.dc<<" "<<stats.peak<<" "<<ctrl.next.q<<" "<<ctrl.next.d
                     <<" "<<ctrl.instructions<<" "<<ctrl.next.stop<<" "<<ctrl.analog
                     <<" "<<active<<" "<<ctrl.in.request_uA<<" "<<ctrl.pending[0]
                     <<" "<<ctrl.pending[1]<<" "<<ctrl.pending[2]<<"\n";
        }
    }
};

#ifndef M4_EXTERNAL_LOAD
int main() {
    Cortex cpu("function.text");
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {
        Circuit rig;rig.name=name;
        rig.run(cpu);
    }
}
#endif
