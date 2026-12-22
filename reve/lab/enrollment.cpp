// Pair the frozen approval and receipt decoders with the new V3 cold path.
// Inputs contain separately observed profiles, installation and receipt images.
#include "../../revc/network/commission.hpp"
#include "../controller/enrollment.h"

namespace installation {
using namespace commission;
template<class T> T load(const byte *&p){
    T data{};
    std::copy_n(p,data.size(),data.begin());
    p+=data.size();
    return data;
}
ENClaim claim(const byte *&p){
    ENClaim result{value(p,8),value(p+8,8),value(p+16,8),value(p+24,8),value(p+32,8),
                   u32(value(p+40,4)),u32(value(p+44,4)),u32(value(p+48,4))};
    p+=52;
    return result;
}
extern "C" unsigned check_enrollment(const byte *bytes,unsigned n,byte *id,unsigned m) {
    if(!bytes || !id || n!=128*3+64*2+52+4+128+52*2+24+8+4 || m!=48)return 0xffffffffu;
    const byte *p=bytes;
    Binding binding{load<Slot>(p),load<Hello>(p)};
    Slot primary=load<Slot>(p),secondary=load<Slot>(p);
    Installed actual=load<Installed>(p);
    Hello live=load<Hello>(p);
    auto readiness=binding.qualify(primary,secondary,actual,live,unsigned(value(p,4)));
    p+=4;
    Reservation receipts{{load<Receipt>(p),load<Receipt>(p)},{load<Receipt>(p),load<Receipt>(p)}};
    ENClaim host=claim(p),peer=claim(p);
    ENLocal local{value(p,8),value(p+8,8),value(p+16,8),0,0};
    p+=24;
    u64 now=value(p,8);
    const auto *q=binding.approved.data();
    unsigned fault=unsigned(readiness)*256u;
    if(!receipts.current(binding.approved,host.previous,host.reserved,peer.reserved))
        fault|=4096u;
    if(host.calibration!=generation(binding.approved) || host.drive!=value(q+16,8) ||
       host.axis!=q[5] || host.profile!=q[6])fault|=8192u;
    bool ready=!fault && value(p+8,4)==1;
    fault|=en_prepare(&local,&host,&peer,now,ready,id);
    // A second call on the same state cannot reissue the reference.
    if(en_prepare(&local,&host,&peer,now,ready,id+24)!=EN_RESTART && !fault)
        return 0xffffffffu;
    return fault;
}
}
