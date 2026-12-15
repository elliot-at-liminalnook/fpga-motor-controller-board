#include "tap.hpp"
#include <string>

static unsigned fold(unsigned h,const Sample16& s) {
    for(auto v:s.word)h=(h^v)*16777619u;
    return h;
}
int main(int argc,char** argv) {
    if(argc!=2)return 8;
    std::string mode=argv[1];
    int mask=mode=="r"?UC_HOOK_MEM_READ:(mode=="w"?UC_HOOK_MEM_WRITE:
        (mode=="rw"?UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE:0));
    if(!mask && mode!="none")return 9;
    RecordCPU core(mask);
    Recorder t{};
    std::string key;
    unsigned count=0;
    while(std::cin>>key>>count) {
        t={};
        if(!(std::cin>>t.session>>t.step>>t.pre>>t.post))return 2;
        for(unsigned i=0;i<count;i++) {
            Observe x{};
            for(auto& v:x.payload.word)if(!(std::cin>>v))return 3;
            if(!(std::cin>>x.tick>>x.tag>>x.code>>x.flags>>x.release>>x.release_session>>x.release_fault))return 4;
            Readout a{};
            unsigned used;
            try {
                used=core.observe(t,x,a);
            } catch (const std::logic_error& error) {
                if(std::string(error.what())=="recorder mismatch")return 10;
                throw;
            }
            unsigned pin=0;
            if(t.mode==PINNED) {
                pin=2166136261u;
                for(unsigned j=0;j<t.taken;j++)pin=fold(pin,t.ram[1u-t.bank][(j+t.begin)&255u]);
            }
            std::cout<<key<<" "<<i<<" "<<a.valid<<" "<<a.reason<<" "<<fold(0,a.item)
               <<" "<<t.mode<<" "<<t.count<<" "<<t.level<<" "<<t.trigger<<" "<<t.taken
               <<" "<<t.left<<" "<<t.incomplete<<" "<<pin<<" "<<t.fault_serial
               <<" "<<t.first_code<<" "<<t.first_tick<<" "<<t.first_tag<<" "<<fold(0,t.first)
               <<" "<<t.all_codes<<" "<<t.lost<<" "<<t.missing<<" "<<t.denied
               <<" "<<t.skipped<<" "<<t.io_error<<" "<<t.old<<" "<<used<<"\n";
        }
    }
    if(!std::cin.eof())return 5;
    for(unsigned i=0;i<16;i++) {
        Recorder damage{};
        damage.session=5;damage.pre=150;damage.post=50;damage.step=10;
        switch(i) {
          case 0:damage.bank=2;break;
          case 1:damage.next=256;break;
          case 2:damage.front=32;break;
          case 3:damage.level=33;break;
          case 4:damage.pre=0;break;
          case 5:damage.post=107;break;
          case 6:damage.step=0;break;
          case 7:damage.skip=10;break;
          case 8:damage.session=0;break;
          case 9:damage.mode=3;break;
          case 10:damage.left=51;break;
          case 11:damage.count=257;break;
          case 12:damage.taken=257;break;
          case 13:damage.mode=FINISHING;break;
          case 14:damage.begin=256;break;
          case 15:damage.continuous=257;break;
        }
        auto before=damage;
        Observe input{};
        Readout observed{};
        core.observe(damage,input,observed);
        if(std::memcmp(&damage,&before,sizeof(damage)) || observed.valid || observed.reason!=1)return 6;
    }
    Recorder full{};
    full.session=2;full.pre=1;full.step=1;
    full.lost=full.denied=full.io_error=full.trigger=full.skipped=full.fault_serial=~0u;
    full.missing=~1u;full.valid=1;
    Observe x{};
    x.flags=LOG_TRIGGER|LOG_FAILED|LOG_CLEAR|LOG_STREAM;
    x.code=7;x.tick=6;
    Readout y{};
    core.observe(full,x,y);
    if((full.lost&full.denied&full.missing&full.io_error&full.skipped&full.fault_serial)!=~0u ||
        full.mode!=ROLLING || full.first_code!=7)return 7;
    std::cout<<"stats "<<sizeof(Recorder)<<" "<<core.deepest<<" "<<core.maximum<<" "
             <<core.nominal<<" "<<core.steps<<" 16\n";
}
