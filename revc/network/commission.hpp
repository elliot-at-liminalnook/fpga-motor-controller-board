// Offline boot identity check. The external manifest, monotonic session
// authority, installed identifiers and proof signals are fixture inputs.
#pragma once
#include "route.hpp"
#include <algorithm>
#include <array>

namespace commission {
using namespace transport;
using Slot=std::array<byte,128>;
using Hello=std::array<byte,64>;
using Installed=std::array<byte,52>;

constexpr unsigned marker=0xc1170b1eu;
constexpr unsigned proofs=0x7fu;

inline u64 generation(const Slot& s) {return value(s.data()+8,8);}

inline bool sealed(const Slot& s) {
    const byte* b=s.data();
    return value(b+124,4)==marker && value(b+120,4)==crc(b,120);
}

inline bool bounded(const Slot& s) {
    // Decoder sanity tests, not product limits. The manifest supplies the
    // considerably tighter per-actuator values, gains and test results.
    const byte* p=s.data();
    if(value(p,4)!=0x4c414343u || p[4]!=1 || !p[5] || p[5]>=255 ||
       !p[6] || p[6]>=255 || p[7]<1 || p[7]>4 || generation(s)==~u64(0))return false;
    for(unsigned pos=8;pos<=56;pos+=8)if(!value(p+pos,8))return false;
    for(unsigned pos=64;pos<=96;pos+=4)if(!value(p+pos,4))return false;
    if(value(p+68,4)>128 || value(p+80,4)>value(p+76,4) ||
       std::abs(sign(p+100,4))>3141593 || value(p+116,4)!=0x210u)return false;
    for(unsigned pos=104;pos<116;pos+=4)if(std::abs(sign(p+pos,4))>1024)return false;
    return true;
}

// Example of a separately powered supervisor's nonvolatile receipt. Read
// two copies at boot. Consume a fresh session in BOTH before enabling.
// No permission from a lone valid copy, even if it has a valid checksum.
using Receipt=std::array<byte,32>;
inline bool bound(const Receipt& x,const Slot& config,u64 count) {
    return value(x.data()+28,4)==marker && crc(x.data(),24)==value(x.data()+24,4) &&
           value(x.data(),8)==value(config.data()+16,8) &&
           value(x.data()+8,8)==generation(config) && value(x.data()+16,8)==count;
}

struct Reservation {
    Receipt prev[2]{},issued[2]{};
    bool current(const Slot& config,u64 highest,u64 requested,u64 session) const {
        return requested>highest && requested==session &&
          prev[0]==prev[1] && issued[0]==issued[1] &&
          bound(prev[0],config,highest) && bound(issued[0],config,requested);
    }
};

enum class Refusal : unsigned {ok=0,approval,missing,conflict,uncommitted,installed,hello,proof};

struct Binding {
    Slot approved{};
    Hello expected{};
    Refusal qualify(const Slot& a,const Slot& b,const Installed& actual,const Hello& live,
                    unsigned checks) const {
        if(!sealed(approved) || !bounded(approved))return Refusal::approval;
        bool found=false;
        for(const Slot* p:{&a,&b}) {
            if(!sealed(*p))continue;
            if(generation(*p)>generation(approved))return Refusal::uncommitted;
            if(generation(*p)!=generation(approved))continue;
            if(*p!=approved)return Refusal::conflict;
            found=true;
        }
        if(!found)return Refusal::missing;
        if(!std::equal(actual.begin(),actual.end(),approved.begin()+16))return Refusal::installed;
        Message m;
        if(!read(live.data(),live.size(),m) || m.kind!=3 || m.axis!=approved[5] ||
           m.profile!=approved[6] || m.session!=value(approved.data()+16,8) ||
           m.when!=value(approved.data()+56,8) || live!=expected)return Refusal::hello;
        if(checks!=proofs)return Refusal::proof;
        return Refusal::ok;
    }
};
}
