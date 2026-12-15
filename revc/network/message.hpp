// Host-side implementation for the Revision C transport experiment.
// Inputs are bounded byte arrays. Never cast a frame to a native struct.
#pragma once
#include <cstdint>
#include <cstddef>

namespace transport {
using u64=std::uint64_t;
using u32=std::uint32_t;
using i64=std::int64_t;
using byte=std::uint8_t;

struct Message {
    unsigned kind=0,axis=0,flags=0,profile=0;
    u64 session=0,number=0,when=0;
    i64 position=0,rate=0,torque=0,first=0,second=0;
    u64 fingerprints[4]={};
};

inline u32 crc(const byte* p,std::size_t len) {
    u32 check=~u32(0);
    for(std::size_t i=0;i<len;i++) {
        check^=p[i];
        for(int bit=0;bit<8;bit++)
            check=(check>>1)^((0u-(check&1u))&0xedb88320u);
    }
    return ~check;
}

inline u64 value(const byte* data,int bytes) {
    u64 word=0;
    for(int i=bytes-1;i>=0;--i)word=(word<<8)|data[i];
    return word;
}

inline i64 sign(const byte* data,int bytes) {
    u64 n=value(data,bytes);
    u64 msb=u64(1)<<(8*bytes-1);
    return n<msb ? i64(n):-1-i64((2*msb-1)-n);
}

inline bool read(const byte* data,std::size_t n,Message& out) {
    out=Message{};
    if(!data || n<4 || data[0]<0x21 || data[0]>0x25)return false;
    auto k=data[0]-0x20;
    auto length=k==3 ? 64u:k<3 ? 48u:32u;
    if(n!=length || !data[1] || data[1]==255 || !data[3] || data[3]==255 ||
       crc(data,n-4)!=value(data+n-4,4))return false;
    Message m{};
    m.kind=k;m.axis=data[1];m.flags=data[2];m.profile=data[3];
    m.session=value(data+4,8);
    if(!m.session)return false;
    if(k==3) {
        m.number=value(data+12,8);
        m.when=value(data+20,8);
        for(int j=0;j<4;++j)m.fingerprints[j]=value(data+28+8*j,8);
        if(m.flags || !m.number || !(m.fingerprints[0]|m.fingerprints[1]) ||
           !(m.fingerprints[2]|m.fingerprints[3]))return false;
    } else {
        m.number=value(data+12,4);m.when=value(data+16,8);
        if(!m.when || (!m.number && k!=2))return false;
        if(k<3) {
            m.position=sign(data+24,8);m.rate=sign(data+32,4);m.torque=sign(data+36,4);
            m.first=k==1?i64(value(data+40,2)):sign(data+40,2);
            m.second=i64(value(data+42,2));
            if(k==1 && (!m.flags || m.flags>4))return false;
            if(k==2 && ((m.flags&128) || (m.flags&3)==3 || (!(m.flags&3) && m.torque)))return false;
        } else {
            m.first=i64(value(data+24,2));m.second=i64(value(data+26,2));
            if(m.flags || m.first>4095 || m.second>4095)return false;
        }
    }
    out=m;
    return true;
}
}
