#pragma once
#include "../controller/current.h"
#include "transducer.hpp"

namespace dyno {
using namespace switched;
constexpr double tick=1./20000;
constexpr double tau=2*std::numbers::pi;
enum Method { SIMPLE, MOMENT, ENDPOINT };
struct Case {
    Motor motor{};
    double bus=0.,speed=0.,initial=0.;
    Analog sensor;
    Converter adc;
    // This clock group captures in a tick at (k/N)*tick + actual offset.
    int n=0,m=0;
    Method method=SIMPLE;
    double offset=0.,scheduled=0.,compensate=0.;
    // A setup profile may differ from the simulated machine.
    Motor configured{};
    double kp_hz=0.,limit=0.,v_gain=0.;
    unsigned carriers=0,mode=0;
    double angle_err=0.,speed_err=0.,mechanical_counts=0.;
    Phases rise{}, fall{};  // error in s at each commanded transition
    double period() const {return tick/carriers;}
    double age() const {
        return method==ENDPOINT ? 1.5-double(m)/n :
            1.5-(m-.5)/n-(scheduled-compensate)/tick;
    }
    double spare() const {
        return (1.-double(m-(method!=ENDPOINT))/n)*tick-scheduled;
    }
    void check() const {
        need(n>=1 && n<=E_MAX_SAMPLES && m>=1 && m<=n &&
             scheduled>=0 && scheduled<tick/n && offset>=0 && offset<tick/n,
             "capture schedule");
        need(method!=ENDPOINT || (n==int(carriers) && m<n && scheduled==compensate),
             "endpoint timing");
        need(carriers>=1 && carriers<=E_MAX_CARRIERS && 4200%carriers==0 &&
             adc.full>0. && adc.rail>=128 && adc.rail<=65536 &&
             std::abs(motor.pairs*speed*tick)<=.5 && configured.R>0 &&
             configured.L>0 && configured.pairs>=1 && configured.K>0 && bus>=2. &&
             age()>0. && age()<=1.5 && spare()>0 && mechanical_counts>=0,
             "dyno outside model domain");
        need(method==SIMPLE || method==MOMENT || method==ENDPOINT,"observer");
    }
    EDrive drive() const {
        unsigned half=4200/carriers;
        return {mode,carriers,half,(half*8+99)/100,
            float(tau*kp_hz*configured.L),float(tau*kp_hz*tick*configured.R),
            float(configured.K/(1.5*configured.pairs*tick)),float(configured.L/tick),
            float(limit),float(1.4*adc.full),2.f,100.f};
    }
};

// A buffer holds the raw measurements and requested widths that have
// already occurred. The estimator can only use a prefix of the current one.
struct Buffer {
    struct Group {int code[3];};
    Group samples[E_MAX_SAMPLES]{};
    EAction command{};
};

struct Readout {
    const Case &p;
    ECalibration cal{};
    EDrive setup;
    EHistory history{};
    unsigned sequence=0;
    EFrame frame{};
    double nominal_turn=0;
    Readout(const Case &spec):p(spec),setup(spec.drive()) {
        p.check();
        cal.count=unsigned(p.n);
        cal.rail=p.adc.rail;
        for(float &v:cal.amperes) v=float(p.adc.full/cal.rail);
        need(e_cal_ok(&cal) && e_drive_ok(&setup),"unusable profile");
        nominal_turn=p.speed*p.motor.pairs*tick*(1+p.speed_err);
    }
    bool endpoint(const Buffer &before,const Buffer &now,EPair &value) const {
        const int n=p.n;
        EPair amp[2],result{0,0};
        for(int k=0;k<=n;++k) {
            int t=p.m-n+k;
            const Buffer &b=t>=0?now:before;
            int index=t>=0?t:t+n;
            const auto &sample=b.samples[index];
            float v[3];
            for(int a=0;a<3;++a) {
                int code=sample.code[a];
                if(code<=-cal.rail || code>=cal.rail-1)return false;
                v[a]=(code-cal.zero[a])*cal.amperes[a];
            }
            amp[k&1]=e_clarke(v[0],v[1],v[2]);
            if(k>0) {
                const auto &action=t>0?now.command:before.command;
                int slot=t>0?t-1:n+t-1;
                if(action.valid!=setup.carriers)return false;
                float d[3];
                for(int a=0;a<3;++a) d[a]=float(action.width[slot][a])/setup.half;
                EPair center=e_mul(frame.axis,e_rot(frame.turn*((k-.5f)/n-.5f)));
                EPair qu;
                double step=p.period()/p.configured.L;
                if(!e_endpoints(amp[(k-1)&1],amp[k&1],center,d,float(p.configured.R*step),
                                frame.turn/n,float(frame.bus*step),&qu))return false;
                result=e_add(result,qu);
            }
        }
        value=e_scale(result,1.f/n);
        return true;
    }
    bool observe(const Buffer &before,const Buffer &now,EPair &value) const {
        if(p.method==ENDPOINT) return endpoint(before,now,value);
        EIntegral a;
        e_begin(&a);
        for(int k=p.m;k<p.n;++k) e_measure(&a,&cal,before.samples[k].code);
        for(int k=0;k<p.m;++k) e_measure(&a,&cal,now.samples[k].code);
        return e_average(&cal,&a,frame.axis,frame.turn,p.method==MOMENT,&value);
    }
    // Ideal timestamped encoder, with optional angular count error. This is
    // the only imposed-speed measurement. A separate study replaces it.
    unsigned update(double at,double command,EAction &out,
                    const Buffer *before=nullptr,const Buffer *now=nullptr) {
        double position=p.initial+p.speed*p.motor.pairs*tick*(at-p.age());
        if(p.mechanical_counts>0) {
            double unit=tau*p.motor.pairs/p.mechanical_counts;
            position=unit*std::round(position/unit);
        }
        C q=rot(position+p.angle_err);
        frame.sequence=++sequence;
        frame.permit=1;
        frame.bus=float(p.bus*(1+p.v_gain));
        frame.request=float(command);
        frame.axis=e_xy(float(q.real()),float(q.imag()));
        frame.turn=float(nominal_turn);
        frame.age=float(p.age());
        frame.current=e_xy(0,0);
        frame.observed=before?observe(*before,*now,frame.current):1;
        return e_control(&setup,&frame,&history,&out);
    }
};

struct Rotor {
    const Case &p;
    Winding plant;
    Receiver sensor[3];
    Converter adc;
    explicit Rotor(const Case &c):p(c),plant(c.motor,c.speed,c.initial),adc(c.adc) {
        for(auto &r:sensor) r.prepare(p.sensor,plant.r,plant.w);
    }
    Work run(int id,Buffer &b) {
        auto sample=[&](int k,double amp,double /* common */,double /* time */) {
            return adc.code(amp,k);
        };
        return capture(id,b,sample);
    }
    template<class Measurement>
    Work capture(int id,Buffer &b,Measurement &sample) {
        const double period=p.period();
        Work work;
        Phases v{};
        int idx=0;
        struct Event {double t; int k; bool high;};
        need(b.command.valid==p.carriers,"missing command");
        for(unsigned carrier=0;carrier<p.carriers;++carrier) {
            std::array<Event,7> edge;
            double now=carrier*period;
            for(int k=0;k<3;++k) {
                double d=double(b.command.width[carrier][k])/(4200/p.carriers);
                double start=now+.5*(1.-d)*period+p.rise[k];
                double end=now+.5*(1.+d)*period+p.fall[k];
                need(start>now && end>start && end<now+period,"nonphysical width");
                edge[k]={start,k,true};
                edge[3+k]={end,k,false};
            }
            std::sort(edge.begin(),edge.begin()+6,[](auto a,auto other){return a.t<other.t;});
            edge[6]={now+period,-1,false};
            for(auto e:edge) {
                double dt=e.t-now;
                if(dt>1.e-16) {
                    const auto curve=plant.make(v);
                    Segment model[]={Segment(sensor[0],curve,0),Segment(sensor[1],curve,1),
                                     Segment(sensor[2],curve,2)};
                    while(idx<p.n) {
                        double measure=idx*(tick/p.n)+p.offset;
                        if(measure>=e.t-1.e-16) break;
                        double t=std::max(0.,measure-now);
                        double decay=std::exp(-plant.r*t);
                        C th=rot(plant.w*t);
                        for(int k=0;k<3;++k) {
                            double reading=model[k].observe(sensor[k],id*tick+measure,t,th,decay);
                            b.samples[idx].code[k]=sample(k,reading,v[k],id*tick+measure);
                        }
                        ++idx;
                    }
                    double decay=std::exp(-plant.r*dt);
                    C th=rot(plant.w*dt);
                    for(int k=0;k<3;++k) model[k].advance(sensor[k],dt,th,decay);
                    plant.advance(curve,dt,work);
                }
                if(e.k>=0) {
                    sensor[e.k].edge(id*tick+e.t,e.high);
                    v[e.k]=e.high?p.bus:0.;
                }
                now=e.t;
            }
        }
        need(idx==p.n && std::abs(work.duration-tick)<1e-14,"incomplete sample buffer");
        return work;
    }
};
} // namespace dyno
