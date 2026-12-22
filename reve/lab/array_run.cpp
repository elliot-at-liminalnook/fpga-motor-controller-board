// Timed message trial. Use the implementations, including the historical
// interpolator, without changing either lease. Spatial scope is one bus.
#include "../controller/pace_table.h"
// Keep the C file byte-identical. Its enum/unsigned EG_GAP ternary
// at standing.h:102 triggers an extra conversion warning in C++.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wextra"
#include "../controller/standing.h"
#pragma GCC diagnostic pop
#include "../controller/stamp.h"
#include "../../revc/network/route.hpp"
#include <iostream>
#include <sstream>
#include <iomanip>
#include <algorithm>
#include <string>
#include <array>
#include <vector>
#include <fstream>
#include <cmath>
#include <stdexcept>

namespace trial {
using i64=std::int64_t;
using u64=std::uint64_t;
using u32=std::uint32_t;
using Word=std::array<std::uint8_t,48>;
constexpr i64 usec=1000000; // ps
constexpr u64 origin=4294966000ull;
constexpr u64 identity=0xe032a801ff2910aaull;
constexpr int slots=20;
constexpr int keys=10;
using Marks=std::array<i64,keys>;

void require(bool ok,const char* text) {
    if(!ok)throw std::runtime_error(text);
}
i64 closest(i64 x,i64 unit) {
    return x>=0?(x+unit/2)/unit:-((-x+unit/2)/unit);
}
std::string hx(const Word& w) {
    std::ostringstream s;
    for(auto b:w)s<<std::hex<<std::setfill('0')<<std::setw(2)<<unsigned(b);
    return s.str();
}
struct Dice {
    u32 state;
    int spread(int radius){
        state^=state<<13;state^=state>>17;state^=state<<5;
        return int(state%unsigned(2*radius+1))-radius;
    }
};
struct Table {
    std::array<u32,256> key{};
    Table(){
        for(unsigned j=0;j<256;j++){
            u32 x=j;
            for(int k=0;k<8;k++)x=x&1?(x>>1)^0xedb88320u:x>>1;
            key[j]=x;
        }
    }
    u32 crc(const Word& w)const {
        u32 value=0xffffffffu;
        for(int j=0;j<44;j++)value=(value>>8)^key[(value^w[j])&255u];
        return ~value;
    }
};
const Table host{};
void put(Word& w,int i,int n,u64 x){
    for(int j=n-1;j>=0;--j)w[i+j]=std::uint8_t(x>>(8*j));
}
int torque(unsigned axis,u32 j){
    int t=int(j%500);
    return (axis%4?1:-1)*(125-std::abs(t%250-125))*(t>=250?-1:1)*2000;
}
Word input(bool stand,unsigned axis,unsigned profile,u64 session,u32 n,u64 now){
    Word w{};
    put(w,0,1,stand?0x31u:0x21u);
    put(w,1,1,axis);
    put(w,2,1,stand?5u:1u);
    put(w,3,1,profile);
    put(w,4,8,session);
    put(w,12,4,n+1u);
    put(w,16,8,now+(stand?1000u:2000u));
    if(!stand)put(w,36,4,u32(torque(axis,n)));
    put(w,44,4,host.crc(w));
    return w;
}
struct Domain {
    u32 id,profile;
    u64 session;
    bool standing;
    ERDomain timer{};
    EGState grant{};
    EGTour incoming{};
    transport::Axis actuator;
    transport::Health checks{};
    int rate=0,osc=0,initial=0; // ppm and ns
    i64 drift=0;
    u64 local=0;
    int age=0;
    u32 done=0;
    Dice device;
    int static_ns;
    u64 roll=0,turned=0,modified=0;
    int min_arm=2000,peak=0;
    i64 worst=0;
    u64 sampled=0,accepted=0,evaluated=0,executed=0,outside=0;
    Word packet{},state{};
    static transport::Limits setup(unsigned axis){
        return transport::Limits{axis,axis%6+1u,1,transport::Loss::release,6.,10.,100.,
                                 .5,4.,20.,2.,.02,0};
    }
    Domain(unsigned axis,int group_error,int ppm,int lag,u32 seed):
        id(axis),profile(axis%6+1),session(identity+axis),standing(bool(axis&1)),
        actuator(setup(axis),session-1),rate(ppm),osc(ppm),device{seed},static_ns(group_error){
        require(lag>20000 && lag<=945000 && abs(rate)<=100,"appointment");
        age=(lag+999)/1000;
        initial=device.spread(240);
        drift=i64(initial)*1000;
        local=(u64{1}<<32)-u64{24000}*id;
        require(!er_origin(&timer,session,1),"epoch law");
        if(standing){
            EGIdentity contract{session,origin+1000,id,profile,2000};
            require(!eg_init(&grant,&contract,session-1,1),"behavior setup");
        }else{
            checks={session,true,true,true,true,true,true,false,false,0.};
            actuator.advance(origin-50,local/480u-50u,checks);
            checks.manual=true;
        }
    }
    // Absolute phase in ps, independent of any timestamp sent by this drive.
    // A fixed CPU frequency applies during one epoch. A change occurs halfway
    // between clock captures rather than being applied retroactively.
    i64 delta(unsigned counts)const{
        return closest(i64{1000000000000}*counts,i64{480}*(1000000+rate));
    }
    void stamp(u32 j,u64 now,int feedback,i64 physical){
        // The state time uses the received marker ONLY. The plant time
        // enters the *check* after packing, never the transmitted estimate.
        EWState value{};
        value.epoch=j+1;
        value.axis=std::uint8_t(id);
        value.profile=std::uint8_t(profile);
        value.session=session;
        i64 ns=i64(now*1000)+closest(i64(feedback-160)*1000,480);
        value.aperture_ns=u64(ns);
        value.bound_ns=1300;
        value.flags=std::uint8_t((done?unsigned(EW_ACTIVE):0u)|(id%4));
        value.applied=done;
        value.current_mA=int((j*11u+id)%60001u)-30000;
        value.supply_mV=42000;
        value.shaft=std::uint16_t((j*id)%16384u);
        value.age_us=65535;
        if(value.flags&3u){
            value.observation=int(j%1700u)-850;
            value.age_us=std::uint16_t(id*3);
        }
        require(ew_encode(state.data(),48,&value) && eg_load(state.data()+44,4)==host.crc(state),
                "state encode");
        i64 error=(ns-i64(now*1000))*1000-physical;
        worst=std::max(worst,std::abs(error));
        outside+=std::abs(error)>value.bound_ns*1000;
        ++sampled;
    }
    Marks cycle(u32 j,int marker,bool corner,int variation){
        // The last 100 us have been fixed at the prior rate since capture.
        // Integrate present rate after this epoch, using the old rate for
        // the already observed edge. There is no look-ahead marker.
        u64 now=origin+1000ull*j;
        i64 ideal=1000ll*marker-drift-100*usec;
        int noise=corner?((id%4<2)?2:-2):device.spread(2);
        int offset=int(closest(ideal*480*(1000000+rate),1000000000000ll))+noise;
        ERLatch sensed{session,j+1ull,7,1200,u32(local)+u32(offset),u32(local)};
        ERPlan plan{};
        require(offset<0 && !er_follow(&timer,&sensed,&plan),"mark out of range");
        ERTable page{};
        require(!er_prepare(&timer,&plan,&page) && !er_review(&page,j+1ull,plan.units),
                "timer page");
        min_arm=std::min(min_arm,-offset/480);
        modified+=unsigned(abs(plan.units));
        turned+=unsigned(abs(plan.units)==8);
        i64 adc=i64(40000)*((id%4<2)?1:-1);
        i64 final=drift-delta(160)+adc;
        if(!(j%500u) && !corner)rate=std::clamp(osc+variation,-100,100);
        i64 issue=i64(200000)*((id%4<2)?1:-1);
        // Hardware release at the named time. Model 0..400 ns *additional*
        // distribution delay after the pulse. Hold and aperture use ±40 ns.
        Marks m{drift,drift-delta(3840)+8000000ll+adc,final+333333ll,
                drift+delta(8000)-16666667ll+issue+200000ll,
                0,0,0,0,0,0};
        stamp(j,now,-offset-48000,final);
        packet=input(standing,id,profile,session,j,now);
        unsigned prefix=0;
        bool sent=false;
        for(int s=0;s<slots;s++){
            u64 device_us=(local+prefix)/480;
            u64 time=now+u64(s)*50;
            if(s==10){
                i64 middle=drift+delta(prefix)-500*usec;
                m[4]=middle;
                m[5]=middle+delta(8000)-16666667ll+issue+200000ll;
            }
            if(standing){
                if(j && !(s%10)){
                    EGTour tour=s==0?incoming:EGTour{};
                    tour.time=time;tour.local=device_us;tour.qualified=1;
                    EGVerdict v{};
                    require(!eg_cycle(&grant,&tour,&v) && v.available && v.epoch==j,"expired authority");
                    require(v.accepted==unsigned(!s) && v.error==(s?unsigned(EG_GAP):0u),"generation");
                    if(!s){accepted++;done=v.epoch;}
                    evaluated++;
                    if(j>=2)executed++;
                }
            }else{
                actuator.advance(time,device_us,checks);
                checks.manual=false;
                if(j>=2){
                    auto& out=actuator.output;
                    require(out.enabled && out.applied==j-1 && !out.w && !out.stiffness && !out.damping,
                       "wrong application");
                    int desired=torque(id,j-2)*(20-s)+torque(id,j-1)*s;
                    require(std::abs(out.tau*20000000.-desired)<1.e-6,"interpolation");
                    done=u32(out.applied);
                    executed++;
                }
                evaluated++;
                if(age>=50*s && age<50*(s+1)){
                    // Delivery on a 50 us boundary follows that boundary's tick.
                    u64 received=(local+prefix)/480+unsigned(age-50*s);
                    auto rc=actuator.accept(packet.data(),48,now+unsigned(age),received);
                    require(rc==transport::Admit::ok,"command refused");
                    peak=std::max(peak,int(actuator.used));
                    sent=true;accepted++;
                }
            }
            i64 now_offset=drift+delta(prefix)-s*50ll*usec;
            if(!s)m[6]=m[7]=m[8]=m[9]=now_offset;
            m[6]=std::min(m[6],now_offset);
            m[7]=std::max(m[7],now_offset);
            i64 gate=drift+delta(prefix+8000u)-s*50ll*usec-16666667ll+issue+200000ll;
            m[8]=std::min(m[8],gate);
            m[9]=std::max(m[9],gate);
            prefix+=page.counts[3*s]+page.counts[3*s+1]+page.counts[3*s+2];
        }
        if(standing){
            incoming.received=1;incoming.length=48;
            incoming.finished=now+unsigned(age);
            std::copy(packet.begin(),packet.end(),incoming.data);
        }else require(sent,"unserved");
        require(prefix==timer.interval,"plan length");
        drift+=delta(prefix)-1000*usec;
        if(u32(local+prefix)<u32(local))roll++;
        local+=prefix;
        return m;
    }
};

struct Column{
    std::vector<u32> rise;
    i64 max=0,min=5000000;
    u32 at=0;
    void observe(i64 span,u32 j){
        require(span>=0 && span<100000000,"spread");
        rise.push_back(u32(span));
        if(span>max){max=span;at=j;}
        min=std::min(min,span);
    }
    void dump(std::ostream& file){
        std::sort(rise.begin(),rise.end());
        auto p=[&](unsigned n){return rise[(rise.size()*n+999)/1000-1];};
        file<<min<<","<<p(500)<<","<<p(990)<<","<<p(999)<<","<<max<<","<<at<<","
            <<std::count_if(rise.begin(),rise.end(),[](auto d){return d>5000000u;})<<"\n";
    }
};

void run(const std::string& folder,const std::string& name){
    auto path=folder+"/"+name;
    std::ifstream in(path+".in");
    std::ofstream dist(path+".dist"),log(path+".log"),stat(path+".counts");
    int size,count,style;
    u32 seed;
    require((in>>size>>count>>style>>seed) && size>=4 && size<=48 && !(size%4) &&
        count>=20 && count<=1000000 && style>=0 && style<=3 && seed && dist && log && stat,"options");
    std::vector<Domain> plant;
    for(int k=1;k<=size;k++){
        int shift,ppm,ready;
        u32 random=0;
        require((in>>shift>>ppm>>ready>>random) && random,"axis");
        plant.emplace_back(k,shift,ppm,ready,random);
    }
    Dice jitter{seed};
    Column report[8];
    for(int i=0;i<count+2;i++){
        int wind=0;
        Marks low{},high{};
        for(auto &d:plant){
            const int k=int(d.id)-1;
            if(k%4==0)wind=jitter.spread(300);
            int sign=k%4<2?1:-1;
            int marker=d.static_ns+wind+d.device.spread(150);
            if(style==1)marker=1200*sign;
            if(style==2)marker=1200*sign*((i/12)%2?1:-1);
            // Poorly compensated path of 15 us, invisibly slewed in 0.1 us steps.
            if(style==3)marker=sign*std::min(15000,100*std::max(0,i-20));
            auto times=d.cycle(unsigned(i),marker,style!=0,jitter.spread(8));
            if(!k)low=high=times;
            for(int t=0;t<keys;t++){
                low[t]=std::min(low[t],times[t]);high[t]=std::max(high[t],times[t]);
            }
            if(i==0 || i==2 || i==count/2 || i==count+1 || i==21){
                log<<i<<","<<d.id<<","<<d.rate<<","<<marker<<","<<d.age<<","<<times[0]
                   <<","<<hx(d.packet)<<","<<hx(d.state)<<","<<d.done<<"\n";
            }
        }
        if(i>=2){
            for(int t=0;t<6;t++)report[t].observe(high[t]-low[t],unsigned(i));
            report[6].observe(high[7]-low[6],unsigned(i));
            report[7].observe(high[9]-low[8],unsigned(i));
        }
    }
    for(auto &col:report)col.dump(dist);
    for(auto &d:plant)stat<<d.id<<","<<d.standing<<","<<d.age<<","<<d.roll<<","<<d.peak
          <<","<<d.min_arm<<","<<d.worst<<","<<d.turned<<","<<d.modified<<","
          <<d.sampled<<","<<d.accepted<<","<<d.evaluated<<","<<d.executed<<","<<d.done<<","<<d.outside<<"\n";
    require(stat && log && dist,"result files");
}
}
int main(int argc,char** argv){
    try{
        if(argc!=3)return 1;
        trial::run(argv[1],argv[2]);
    }catch(const std::exception& e){
        std::cerr<<e.what()<<"\n";
        return 2;
    }
}
