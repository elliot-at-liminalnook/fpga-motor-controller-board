#pragma once
#include "../controller/land_check.h"
#include "../controller/tandem.h"
#include "../controller/stance.h"
// Host and sensor sources put only profile identity, relative timing,
// measured displacement and integrity codes on the two links.
namespace permit_test {
enum class Change {
    normal,arrival,freeze,offset,latency,compliant,shared,cache,wait,
    profile,feed,early,shaped,quiet,missing,damaged,old,late,time,
    stop,retag,reversed,creep,power,both
};
struct Notes {
    double position,age,word,read_um,request,proposal,issued,estimate,reason,match,
           delta,due,host,sensor,previous,altered,vertical,travel,load,peak;
};
static thread_local Change change;
extern thread_local bool lose_rotor;
static thread_local double *scope;
extern "C" int set_land_check(int scenario, double *log,int n,int columns){
    if(n!=8000 || sizeof(Notes)!=columns*sizeof(double) || !log ||
       scenario<0 || scenario>int(Change::both))return -1;
    change=Change(scenario);lose_rotor=change==Change::both;
    scope=log;
    return 0;
}
inline void le(uint8_t *to,uint64_t x,unsigned n) {
    for(unsigned k=0;k<n;k++)to[k]=uint8_t(x>>(8*k));
}
inline void renew(EGTour& p,const EGIdentity& id,unsigned j) {
    p={};p.time=p.local=id.first+j*500u;p.qualified=1;
    if(j&1u)return;
    p.received=1;p.length=48;
    // Last checked frame in the 48-axis, four-per-region gigabit schedule.
    p.finished=p.time-666u;
    auto b=p.data;
    b[0]=0x31;b[1]=uint8_t(id.axis);b[2]=5;b[3]=uint8_t(id.profile);
    le(b+4,id.session,8);le(b+12,j/2+1,4);le(b+16,p.time,8);
    le(b+44,eg_crc(b),4);
}
inline void measure(EVFrame &f,uint64_t when,unsigned j,int readout,uint32_t id) {
    f={};f.now=when;f.event=when-500u;f.qualified=1;f.count=32;
    auto b=f.data;
    b[0]=0xe5;b[1]=4;b[2]=1;
    le(b+4,id,4);le(b+8,j+1u,4);le(b+12,f.event,4);
    le(b+16,uint32_t(readout),3);
    le(b+28,ev_crc(b),4);
}
struct Inspect {
    EGIdentity id{7021u,4294960000ull,17u,83u,2000u};
    static constexpr unsigned binding=1247u;
    EGState renewal{};
    EVStream port{id.first-500u,binding,4,1,500,495,505,0,0};
    EYCheck compare{};
    ETandem movement{};
    EGTour command{};
    EVFrame observation{};
    int saved=0,scale=0,prior=0,word=0;
    explicit Inspect(int sign):scale(-sign*18326) {
        if(!scope || (sign!=-1&&sign!=1) ||
           eg_init(&renewal,&id,7020,1) || ey_begin(&compare,&id,7020,1,binding))
           throw std::runtime_error("landing initialization");
    }
    void sense(int i,EFootSample &sample,unsigned actual,double absolute) {
        auto j=unsigned(i/10);
        renew(command,id,j);
        int reading=int(std::round(absolute*1.e6));
        if(change==Change::offset)
            reading+=460;
        if(change==Change::creep)reading+=std::min(500,int(j)*2/10*20);
        if(change==Change::compliant && i>=300)reading+=800;
        measure(observation,command.time,j,reading,binding);
        // The damaged-link comparisons below only alter the shadow input.
        // Keep the unprotected continuation for physical scoring.
        EGVerdict grant{};
        EVSample data{};
        if(eg_cycle(&renewal,&command,&grant) || !grant.available ||
           ev_take(&port,&observation,&data))throw std::runtime_error("link");
        sample.compression=float(data.value[0]*1.e-6);
        sample.age_us=data.age;sample.permission=grant.available;
        if(change==Change::cache && i>=300)sample.compression=.002f;
        if(change==Change::wait && i<400)sample.compression=0.f;
        if(change==Change::shared && i>=300) {
            // A plausible stuck pair. Closing diagnostics over this
            // hardware does not establish the real contact force.
            actual=unsigned(saved);
        }else saved=int(actual);
        if(i==300) {
            if(change==Change::missing)command.received=0;
            if(change==Change::damaged)observation.data[16]^=1u;
            if(change==Change::late)command.finished=command.time-54u;
            if(change==Change::old) {
                le(observation.data+8,j,4);le(observation.data+28,ev_crc(observation.data),4);
            }
            if(change==Change::time)observation.event-=5u;
            if(change==Change::retag) {
                command.data[3]=82;le(command.data+44,eg_crc(command.data),4);
            }
        }
        word=int(actual);
        ETCapture pair{j,1u,actual,500u,525u,reading};
        ed_compare(&movement,scale,&pair);
    }
    void verify(int i,double goal,int delivered) {
        bool sample=(i%10==0);
        int proposed=int(std::nearbyint(goal*1000.));
        unsigned ok=!(change==Change::stop && i==303);
        EYRead request{unsigned(i),sample?&command:nullptr,sample?&observation:nullptr,
                       proposed,delivered,ok};
        int previous=compare.shaped;
        unsigned error=ey_reject(&compare,&request);
        Notes log{double(compare.position),double(observation.now-observation.event),double(word),
          double(ev_signed(observation.data+16)),double(proposed),double(compare.proposed),
          double(delivered),double(compare.shaped),double(error),double(movement.error),
          double(movement.error_um),double(compare.alarm),double(command.received),
          double(observation.count),double(previous),double(delivered-prior),0.,0.,0.,0.};
        std::memcpy(scope+i*sizeof(log)/sizeof(double),&log,sizeof(log));
        prior=delivered;
    }
    void physical(int i,double speed,double stroke,double pressure,double amps){
        double *tail=scope+(i+1)*sizeof(Notes)/sizeof(double)-4;
        tail[0]=speed;tail[1]=stroke;tail[2]=pressure;tail[3]=amps;
    }
};
} // namespace permit_test
