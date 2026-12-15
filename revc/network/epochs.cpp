// Host-side command receiver and external timing reference experiment.
// Fixed point units are one millionth of a 168 MHz clock period.
#include "route.hpp"
#include "discipline.hpp"
#include <array>
#include <iostream>
#include <vector>
#include <limits>
#include <stdexcept>
#include <string>

using namespace sync_test;
using namespace transport;
static constexpr Wide us=168000000,ns=168000,one=1000000;
static constexpr u64 zero=4294962000ULL,serial=0x5340261100000002ULL;

void require(bool test,const char* what) {
    if(!test)throw std::logic_error(what);
}
struct Sequence {
    Count x;
    int uniform(unsigned a) {
        x^=x<<13;x^=x>>17;x^=x<<5;
        return int(x%(2*a+1))-int(a);
    }
};

struct Range {
    Wide lo=std::numeric_limits<Wide>::max(),hi=std::numeric_limits<Wide>::min();
    void add(Wide x) {if(x<lo)lo=x;if(x>hi)hi=x;}
    unsigned spread() const {return unsigned((hi-lo+ns-1)/ns);}
};

struct Summary {
    // 1 ns bins rounded up per epoch, including the maximum.
    std::vector<unsigned> hist=std::vector<unsigned>(20001);
    unsigned peak=0,when=0,bad=0;
    u64 sum=0;
    void observe(unsigned k,unsigned n) {
        require(n<hist.size(),"time excursion outside histogram");
        ++hist[n];
        if(n>peak) {peak=n;when=k;}
        bad+=n>5000;sum+=n;
    }
    unsigned quantile(unsigned target) const {
        unsigned n=0;
        for(unsigned i=0;i<hist.size();++i)if((n+=hist[i])>=target)return i;
        throw std::logic_error("percentile");
    }
    void emit(const char* key,unsigned count) const {
        std::cout<<key<<" "<<sum<<" "<<quantile((count+1)/2)<<" "
            <<quantile((count*99u+99u)/100u)<<" "<<quantile((count*999u+999u)/1000u)
            <<" "<<peak<<" "<<when<<" "<<bad<<"\n";
    }
};

struct Generator {
    Count table[256]={};
    Generator() {
        for(unsigned j=0;j<256;j++) {
            Count v=j;
            for(int k=0;k<8;k++)v=(v>>1)^((0u-(v&1u))&0xedb88320u);
            table[j]=v;
        }
    }
    static void put(byte* b,int n,u64 word) {
        for(int k=0;k<n;k++) {b[k]=byte(word);word>>=8;}
    }
    static int target(unsigned j,unsigned i) {
        if(!j)return 0;
        // Small reversible joint commands in micro-newton-metres.
        int phase=int((j+37*i)%200u);
        return ((phase<=100?phase:200-phase)-50)*100;
    }
    void generate(byte* b,unsigned axis,unsigned kind,unsigned j) const {
        put(b,4,0x10021u|(axis<<8)|(kind<<24));
        put(b+4,8,serial);put(b+12,4,j+1);
        put(b+16,8,zero+1000u*(u64(j)+2));
        put(b+36,4,u64(target(j,axis)));
        Count crc=~Count(0);
        for(int k=0;k<44;k++)crc=(crc>>8)^table[(crc^b[k])&255u];
        put(b+44,4,~crc);
    }
};

struct Motor {
    unsigned id;
    bool six;
    int ppm,old;
    int shift;
    Wide phase;
    u64 total;
    Count stamp;
    Discipline servo;
    Axis axis;
    Health h{serial,true,true,true,true,true,true,false,false,0.};
    Motor(unsigned i,bool stagger,bool seven,Sequence& gen):
        id(i+1),six(!seven && i%4==1),ppm(gen.uniform(100)),old(ppm),
        shift(stagger?(six?124:-120):0),
        phase(one*shift+ns*gen.uniform(100)),total(0x10000000ULL+168000*i),
        stamp(0xffff0000u+i*500),servo(serial,1,shift),
        axis(Limits{id,1+i%3,1,Loss::release,1.,20.,300.,1.,15.,1.,1.,.01,0}) {
        axis.advance(zero-50,total/168-50,h);
        h.manual=true;
    }
};

int main(int argc,char** argv) {
    require(argc==12,"axes epochs seed shift seven bias jitter cable mode earliest latest");
    auto arg=[&](int n) {return unsigned(std::stoul(argv[n]));};
    auto count=arg(1),epochs=arg(2);
    Sequence gen{arg(3)};
    bool stagger=arg(4),seven=arg(5);
    auto bias=arg(6),jitter=arg(7),cable=arg(8),mode=arg(9),early=arg(10),late=arg(11);
    require((count==24 || count==48) && epochs && epochs<=1000000 &&
            gen.x && bias+jitter+cable<=1200 && early>30000 && early<=late &&
            late<=945000 && mode<=2,"scenario");
    std::vector<Motor> axes;
    for(unsigned i=0;i<count;++i)axes.emplace_back(i,stagger,seven,gen);
    Generator genmsg;
    enum Field { BOUNDARY,APPLICATION,ANGLE,FIRST,CENTRE,LAST,ERROR,FACTOR,SIZE };
    const char* fields[SIZE]={"boundary","application","angle","first","centre","last","error","correction"};
    std::array<Summary,SIZE> summary{};
    u64 ticks=0,accepted=0,applied=0,wraps=0,adjusted=0,above=0;
    int min_lead=2000;
    std::vector<int> path;
    for(unsigned region=0;region<count/4;++region)
        path.push_back(region==0?int(bias):region==1?-int(bias):gen.uniform(bias));
    for(unsigned k=0;k<epochs;++k) {
        Range record[SIZE]{};
        int beacon=0;
        for(unsigned i=0;i<count;++i) {
            auto& m=axes[i];
            if(i%4==0)beacon=path[i/4]+gen.uniform(jitter);
            if(!(k%31))m.ppm=std::clamp(m.ppm+gen.uniform(7),-100,100);
            int uncertainty=gen.uniform(2),wire=beacon+gen.uniform(cable);
            if(mode==1) { // Simultaneous phase extremes and opposing drift.
                int sign=((i/4)%2)?-1:1;
                wire=sign*int(bias+jitter+cable);
                uncertainty=2*sign;
                m.ppm=sign*100;
            } else if(mode==2) {
                const int sign=(((i/4)+(k/8))%2)?-1:1;
                wire=sign*int(bias+jitter+cable);
                uncertainty=2*sign;m.ppm=-100*sign;
            }
            auto q=one+m.ppm;
            Wide displacement=ns*wire-m.phase;
            int offset=int((displacement+(displacement>=0?q/2:-q/2))/q)+uncertainty;
            Marker cap{m.stamp+Count(offset),healthy,bias+jitter+cable,serial,u64(k)+1};
            require(m.servo.load(m.stamp,cap) && m.servo.ready(k+1),"timing rejected");
            int delta=m.servo.trim.units*4;
            Wide frame=m.phase;
            record[BOUNDARY].add(frame);
            record[APPLICATION].add(frame+tick*Wide(m.ppm));
            Wide previous=one+m.old;
            // These are timing origins, not simultaneous sensor readings.
            record[FIRST].add(frame-previous*(m.six?9768:9480));
            record[CENTRE].add(frame-previous*(m.six?6268:5880));
            record[LAST].add(frame-previous*(m.six?2768:2280));
            record[ANGLE].add(frame-previous*(m.six?6292:(i%4==3?5912:5904)));
            record[ERROR].add(0);
            record[ERROR].add(std::abs(frame-one*m.shift));
            record[FACTOR].add(0);
            record[FACTOR].add(std::abs(delta)*one);
            int lag=int(early)+int((u64(late-early)*(gen.uniform(32767)+32767))/65534u);
            if(i==count-1)lag=int(late);
            byte bytes[48]{};
            bool admitted=false;
            Wide local_frame=frame;
            if(!mode)genmsg.generate(bytes,m.id,m.axis.limit.profile,k);
            if(k<2 && i<2 && !mode) {
                static constexpr char hex[]="0123456789abcdef";
                std::cout<<"message ";
                for(byte c:bytes)std::cout<<hex[c>>4]<<hex[c&15];
                std::cout<<"\n";
            }
            unsigned check=0;
            for(int j=0;j<steps;++j) {
                int duration=tick+m.servo.trim.at(j);
                require(duration>=8396 && duration<=8404 && !(duration%4),"period quantum");
                if(duration!=tick)++adjusted;
                if(!mode) {
                    u64 now=zero+u64(k)*1000+50*j;
                    m.axis.advance(now,m.total/168,m.h);
                    m.h.manual=false;++ticks;
                    require(m.axis.state!=State::blocked,"clock or control loss");
                    if(k>=2) {
                        require(m.axis.output.enabled && m.axis.output.applied==k-1,
                                "unexpected command generation");
                        int a=Generator::target(k-2,m.id),b=Generator::target(k-1,m.id);
                        double want=(a+(b-a)*.05*j)*1.e-6;
                        require(std::abs(m.axis.output.tau-want)<1.e-12,"interpolation");
                        if(!j)++applied;
                    } else require(!m.axis.output.enabled,"early activation");
                    if(!admitted && local_frame>=Wide(lag)*ns) {
                        require(m.axis.accept(bytes,48,now,m.total/168)==Admit::ok,"command rejected");
                        min_lead=std::min(min_lead,2000-50*j);
                        admitted=true;++accepted;
                    }
                }
                m.total+=duration;
                local_frame+=q*duration;
                check+=duration;
            }
            require((admitted || mode) && int(check)==period+delta,"delivery history");
            m.old=m.ppm;
            m.phase=local_frame-1000*us;
            above+=std::abs(m.phase-m.shift*one)>ns*1340;
            wraps+=m.stamp+check<m.stamp;
            m.stamp+=check;
        }
        for(int type=0;type<SIZE;++type)summary[type].observe(k,record[type].spread());
        if(k<5 || k==epochs-1 || k%10000==0) {
            std::cout<<"epoch "<<k;
            for(auto& x:record)std::cout<<" "<<x.lo<<" "<<x.hi;
            std::cout<<"\n";
        }
    }
    std::cout<<"total "<<ticks<<" "<<accepted<<" "<<applied<<" "<<wraps<<" "
             <<adjusted<<" "<<above<<" "<<min_lead<<"\n";
    for(int i=0;i<SIZE;i++)summary[i].emit(fields[i],epochs);
}
