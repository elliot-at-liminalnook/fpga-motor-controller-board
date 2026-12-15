#include "magnetic.hpp"
#include "referee.hpp"

// The observer has no access to the motor truth. It samples the existing
// pair of secondary analog outputs before the main ADC, with a separate
// assumed reference, sample timer, quantization, latency and veto.
template<class Base>
struct Supervised:Base {
    using Base::Base;
    Referee observer;
    std::string error;
    int pairs=0,lag=0,enabled=0,disable=-1;
    double reference=1.;
    int jump=0,jumped=0,midpoint_mode=0;
    uint32_t midpoint_rng=0;
    double skew=0.,gain=0.,bias=0.,filter=0.,input[2]={},visible[2]={};
    int serial=0,timing=0;
    double first=0.,period=0.,due=0.,angle_time=0.,jitter=0.;
    unsigned count=0;
    int offset=0;
    bool hard=false;
    uint32_t rng=0;
    struct Slice {
        int values[2]={},samples=0,datum=0;
        // Retain raw words for the alternative processor experiment.
        uint16_t measurements[150];
        Slice() {std::fill_n(measurements,150,uint16_t(2048));}
        bool good=true;
        int position=-1;
    };
    std::vector<Slice> windows;
    double copy[2]={},grant=0.;

    double noise() {
        double sum=-6.;
        for(int j=0;j<12;++j) {
            rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;
            sum+=(rng+.5)/4294967296.;
        }
        return sum;
    }
    void prepared(Circuit& c) override {
        Base::prepared(c);
        require(bool(std::cin>>error>>jump>>midpoint_mode>>reference>>pairs>>skew>>gain>>bias>>filter>>lag>>enabled>>offset>>rng) &&
            rng && midpoint_mode>=0 && midpoint_mode<=3 && (jump==0 || std::abs(jump)==64) && reference>.90 && reference<1.10 && pairs>=3 && pairs<=50 && std::abs(skew)<=6. && gain>0. && filter>=0.
            && filter<=3. && lag>=0 && lag<=5 && enabled>=0 && enabled<8
            && offset>=-100 && offset<=100 && this->sense.secondary>0.,"observer input");
        count=unsigned(c.previous)&4095u;
        midpoint_rng=rng^0x6645a998u;
        require(midpoint_rng!=0,"midpoint seed");
        // The start of the main current window precedes the frame boundary.
        // Edge alignment is hypothetical. Independently perturb it here.
        first=skew*1.e-6-c.ctrl.shift*tick;
        period=frame_s/(2*pairs);
        due=first+.5*period;
        angle_time=first+.5*frame_s-filter*1.e-6;
        require(first<0. && angle_time>0. && c.motor.p.poles==7,"alignment");
        windows.resize(c.frames+1);
        // Before switching, use zero-code prefill like the primary path.
        while(due<0.) {
            ++windows[0].samples;
            ++serial;
            due=first+(serial+.5)*period;
        }
        filter*=1.e-6;
    }
    void pulse(unsigned at,int value) override {
        Base::pulse(at,value);
        count=unsigned(value)&4095u;
    }
    void begin(Circuit& c,int k) override {
        Base::begin(c,k);
        if(k==c.origin && error=="jam")c.speed=0.;
    }
    void motion(Circuit& c,double dt) override {
        Base::motion(c,dt);
        auto& s=this->sense;
        // Read the last delivered encoder count. The event inside this
        // plant step has not yet been delivered to either counter.
        if(s.time>=angle_time) {
            auto& v=windows.at(timing);
            v.position=(int(count)+offset+4096+(error=="backward"?2048:0))&4095;
            ++timing;
            angle_time=first+(timing+.5)*frame_s-filter;
        }
        double alpha=filter>0. ? -std::expm1(-dt/filter):1.;
        for(int j=0;j<2;++j) {
            double x=s.backup[j].read(s.time);
            if(filter>0.)visible[j]+=(input[j]-visible[j])*alpha+
                                       (x-input[j])*(1.-alpha*filter/dt);
            else visible[j]=x;
            input[j]=x;
        }
        if(s.time>=due) {
            // The nearest available state just after the sampling instant.
            jitter=std::max(jitter,s.time-due);
            require(s.time-due<=frame_s/(1800.*c.oversample)+1.e-14,"sample latency");
            auto& w=windows.at(serial/(2*pairs));
            int phase=serial&1;
            double x=visible[phase]*s.witness_gain+s.witness_offset;
            if((c.broken && error=="shared") || error=="both")x*=.5;
            if(c.broken && error=="observer")x=0.;
            // Independent Gaussian approximations. No assumption of
            // identical noise at staggered times on the same analog node.
            x=(x+s.hall*noise())*gain+bias*(phase ? -1.:1.);
            long code=std::lround((2048.+x/s.quantum)/reference-2048.+.5*noise());
            if(jump && midpoint_mode!=2 && serial==c.origin*(2*pairs)+pairs) {
                code+=jump;
                ++jumped;
            }
            w.good&=code> -2048 && code<2047;
            int clipped=int(std::clamp(code,-2048l,2047l));
            w.values[phase]+=clipped;
            w.measurements[w.samples]=uint16_t(clipped+2048);
            // A second converter observes the source midpoint during
            // alternate samples. It does not know the actual ADC ratio.
            if(midpoint_mode && phase==0) {
                std::swap(rng,midpoint_rng);
                auto center=std::lround(2048./reference-2048.+.5*noise());
                std::swap(rng,midpoint_rng);
                if(midpoint_mode==3 && c.broken)center=-2048;
                if(midpoint_mode==2 && jump && serial==c.origin*2*pairs+2*(pairs/2)) {
                    center+=jump;
                    ++jumped;
                }
                w.good&=center> -2048 && center<2047;
                w.datum+=int(std::clamp(center,-2048l,2047l));
                w.measurements[pairs*2+w.samples/2]=uint16_t(2048+std::clamp(center,-2048l,2047l));
            }
            ++w.samples;
            ++serial;
            due=first+(serial+.5)*period;
        }
    }
    void convert(Circuit& c,unsigned k) override {
        Base::convert(c,k);
        // Inject before the MCU's ADC reads (window can straddle onset).
        if(error=="both" || (c.broken && (error=="shared" || error=="attenuate")))
            for(auto& v:c.ctrl.in.raw[k])
                v=2048+std::lround((int(v)-2048)*(error=="attenuate" ? .90:.5));
    }
    void sample(Circuit& c,unsigned at) override {
        Base::sample(c,at);
        auto& h=c.ctrl;
        auto& in=h.in;
        grant=in.request_uA*1.e-6;
        if(error=="backward")in.angle^=32768u;
        // A substituted buffer has valid transfer metadata, even for
        // samples copied from a previous interval. A corrupt local command
        // leaves the independent grant unchanged.
        if(c.broken) {
            if(error=="wrong")in.request_uA=-in.request_uA;
            if(error=="double")in.request_uA*=2;
            if(error=="angle")in.angle^=32768u;
            if(error=="sector")in.angle=(in.angle+16384u)&65535u;
            if(error=="zero" || (error=="once" && this->frame==unsigned(c.origin)))
                for(unsigned i=0;i<h.cfg.n;++i)
                    for(auto& v:in.raw[i])v=2048;
        }
        // Hypothetical report of the control inputs in signed 12-bit
        // equivalent codes. A communication channel is not implemented.
        for(int j=0;j<2;++j) {
            int sum=0;
            for(unsigned i=0;i<h.cfg.n;++i)sum+=int(in.raw[i][j])-2048;
            copy[j]=std::lround((sum-h.cfg.zero[j])/double(h.cfg.n))*this->sense.quantum;
        }
    }
    virtual unsigned permit(const Circuit&,int,const Referee::Reading&,const Referee::Check& check,
                            const Slice&) {return check.stop;}
    virtual void extra() {}
    bool report(Circuit& c,int k,double current,double peak) override {
        require(this->arrivals==this->groups,"incomplete MCU readings");
        auto& h=c.ctrl;
        this->controller.finish(h.instructions);
        if(this->acceleration && k+1==c.frames)
            require(std::abs(c.motor.joint.w-c.speed)<1.e-7,"incomplete speed rise");
        if(k+1==c.frames)require(jumped==(jump!=0),"missing converter defect");
        auto& w=windows.at(k);
        require(w.samples==pairs*2 && w.position>=0,"observer window");
        double unit=this->sense.quantum/pairs;
        w.good&=std::abs(w.datum)<=51*pairs;
        Referee::Reading r{{copy[0],copy[1]},{(w.values[0]-w.datum)*unit,(w.values[1]-w.datum)*unit},
                    grant,unsigned(w.position),w.good && !(c.broken && error=="timeout")};
        auto y=observer.observe(r,c.span);
        if(h.analog && (disable<0 || k<=disable))hard=true;
        unsigned disposition=permit(c,k,r,y,w);
        if(disable<0 && enabled && (disposition & (unsigned(enabled)|Referee::DATA)))
            disable=k+lag;
        bool applied=disable>=0 && k>=disable;
        if(applied)h.analog=true;
        std::cout<<c.name<<" "<<k<<" "<<c.active<<" "<<h.next.stop<<" "<<hard<<" "
            <<applied<<" "<<current<<" "<<peak<<" "<<h.next.q<<" "<<grant<<" "
            <<copy[0]<<" "<<copy[1]<<" "<<r.local[0]<<" "<<r.local[1]<<" "
            <<w.position<<" "<<r.valid<<" "<<y.amplitude<<" "<<y.q<<" "<<y.d<<" "
            <<y.warning<<" "<<y.immediate<<" "<<y.stop<<" "<<w.datum<<" "<<jitter*1.e9;
        extra();
        std::cout<<"\n";
        return true;
    }
};

#ifndef SEPARATE_OBSERVER
int main() {
    Cortex cpu("function.text");
    Collector capture("collect.text");
    TraceCost a(capture,"collect.cost"),b(cpu,"step.cost");
    std::cout<<std::setprecision(12);
    std::string name;
    int magnetic;
    while(std::cin>>name>>magnetic) {
        Circuit rig;
        rig.name=name;
        if(magnetic) {
            Supervised<Magnetic> scenario(capture,a,b);
            rig.coupling=&scenario;
            rig.run(cpu);
        } else {
            Supervised<Joined> scenario(capture,a,b);
            rig.coupling=&scenario;
            rig.run(cpu);
        }
    }
}
#endif
