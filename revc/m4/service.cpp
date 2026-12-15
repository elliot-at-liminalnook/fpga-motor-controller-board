#define PAIRING_ARM
#include "../test/pairing.cpp"
#include "collector.hpp"
#include <cmath>
using pairing::check;

// Capture the actual sequence of executed addresses in each independent
// call. Derive timing scenarios from the disassembly in a separate step.
struct Log {
    std::vector<unsigned> pc;
    uc_hook hook{};
    static void visit(uc_engine*,uint64_t address,uint32_t,void* user) {
        Log& x=*static_cast<Log*>(user);
        x.pc.push_back(unsigned(address-Cortex::code));
    }
    explicit Log(Cortex& core) {
        core.test(uc_hook_add(core.u,&hook,UC_HOOK_CODE,(void*)visit,this,core.code,core.done));
    }
    void show(unsigned count) {
        check(count==pc.size() && count && pc[0]==0,"missing executed addresses");
        std::cout<<" "<<count;
        for(auto addr:pc)std::cout<<" "<<addr;
        pc.clear();
    }
};

struct ReaderTest {
    Collector receiver{"collect.text"};
    void operator()(const CapturePacket& x,Reader& p,Decoded& y) {
        auto copy=p;
        Decoded answer{};
        reconstruct(&x,&copy,&answer);
        receiver.simulate(x,p,y);
        check(!std::memcmp(&copy,&p,sizeof(p)) && !std::memcmp(&y,&answer,sizeof(y)),
              "capture disagreement");
    }
};

int main() {
    Cortex cpu("function.text");
    ReaderTest reader;
    pairing::damage(reader);
    Log a(reader.receiver),b(cpu);
    for(unsigned pitch:{0,45000,12886,6443,5369,2684,1342,1074,895,736,671,537,350}) {
        for(int d:{1,-1})for(int route:{0,1})for(unsigned k:{0,1,2}) {
            unsigned space=pitch ? pitch:10000000;
            unsigned first=k==0 ? 1u:k==1 ? space/2:space;
            pairing::Train train{pitch ? first : space,space,d};
            auto p=train.start();
            Settings s{};
            s.span=80.f;s.units=80.f/(7.f*1638.4f);s.inverse_bus=1.f/48;
            s.cap_A=60.f;s.n=7;s.half=1400;s.timer=1;
            for(unsigned j=0;j<4096;j++)
                s.sine[j]=std::lround(std::sin(j*2.*std::acos(-1.)/4096.)*32767.);
            s.ff_V=float((.08/1.5)*2.*std::acos(-1.)/(4.*65536.*7*50.e-6));
            s.predict=.30075f;
            s.kp=route ? .7f:.09f;
            s.ki=.014f;
            History h{};
            cpu.setup(s);
            for(unsigned n=1;n<=12;++n) {
                unsigned end=n*EDGE_TICKS;
                auto x=train.frame(end,205,180,n%2==0 ? 32:72);
                Decoded y{};
                reader(x,p,y);
                train.verify(p,y,end);
                Measurements in{};
                in.ready=31;in.sequence=n;in.enable=1;in.angle=(y.angle*112u)&65535;
                in.timed_span=y.velocity.span;in.age=y.velocity.age;
                for(auto& group:in.raw)for(auto& word:group)word=2048;
                in.request_uA=route ? d*60000000:0;
                Result result{};
                cpu.compare(s,in,h,result);
                check(!result.stop,"timing exercise stopped");
                std::cout<<pitch<<" "<<d<<" "<<route<<" "<<k<<" "<<n<<" "
                         <<y.records<<" "<<y.ambiguous;
                a.show(reader.receiver.instructions);
                b.show(cpu.instructions);
                std::cout<<"\n";
            }
        }
    }
}
