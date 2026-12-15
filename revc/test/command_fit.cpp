// Native interface test for the existing torque permission, sender and decoder.
// Peripheral timing, switch targets and the two phase readings are placeholders.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include "../m0/intention.c"
#include "request_stage.c" // unmodified, next to the request-report version of its header

struct Settings {
    unsigned n,session;
    float units;
    unsigned short polynomial[256];
};
struct Result {
    unsigned pulse[3];
    unsigned short wire[8];
};
#include "../m4/share_request.h"

using Row=std::array<int,21>;

static void store(unsigned char* buf,unsigned v) {
    for(int i=0;i<4;++i)buf[i]=static_cast<unsigned char>(v>>(8*i));
}

static unsigned crc(unsigned v) {
    for(int j=0;j<8;++j)v=(v>>1)^((v&1u)?0xedb88320u:0u);
    return v;
}

struct Grants {
    Binding binding{};
    Delivery delivery{};
    Grants() {
        binding.group=binding.session0=binding.tag=1;
        for(unsigned k=0;k<256;++k)binding.table[k]=crc(k);
        delivery.sequence=3;delivery.now0=500;delivery.due0=2000;delivery.size=48;
        auto* p=delivery.wire;
        p[0]=0x26;p[1]=1;p[2]=1;p[3]=4;
        store(p+4,1);store(p+12,3);store(p+16,2000);store(p+24,1);
        for(unsigned i=0;i<4;++i) {
            p[28+i*4]=i+1;p[29+i*4]=1;
            binding.key[i]=257+i;
            // Maximal permitted decoder parameters. Not an operating proposal.
            binding.cap[i]=13107;binding.change[i]=26214;
        }
    }
    Row ramp(int delta) {
        int start=delta<0 ? 13107:-13107;
        delivery.previous[0]=start;
        auto* p=delivery.wire;
        p[30]=static_cast<unsigned char>(start+delta);
        p[31]=static_cast<unsigned char>(unsigned(start+delta)>>8);
        unsigned v=~0u;
        for(int i=0;i<44;++i)v=crc(v^p[i]);
        store(p+44,~v);
        Proposal out{};
        intention(&delivery,&out,&binding);
        assert(!out.reject && out.ready==3 && out.next[0]==start+delta);
        Row q{};
        for(int j=0;j<20;++j)q[j]=out.row[j]-start;
        q[20]=out.next[0]-start;
        return q;
    }
};

struct Reports {
    TagSetup decoder{};
    Settings encoder{};
    unsigned count=0;
    Reports() {
        encoder.n=6;
        encoder.session=decoder.session=0x59b1;
        for(unsigned k=0;k<256;++k) {
            unsigned v=k<<8;
            for(int j=0;j<16;++j) {
                v=((v<<1)&65535u)^((v&32768u)?0x3d65u:0u);
                if(j==7)decoder.table[k]=encoder.polynomial[k]=static_cast<unsigned short>(v);
            }
            decoder.upper[k]=static_cast<unsigned short>(v);
        }
    }
    int sample(int span,int microamps,int previous,unsigned& repeated) {
        assert((span==40 || span==80) && std::abs(microamps)<=span*750000);
        encoder.units=float(span/(1638.4*encoder.n));
        Result r{{700,700,700},{}};
        report_request(&encoder,&r,++count,0,0,float(microamps)*.000001f);
        int code=(int(r.wire[6])^32768)-32768;
        PulsePacket p{};
        p.sequence=count;p.received=8;p.elapsed=956;
        p.now=3875*32;p.previous=p.now-3875;
        std::copy_n(r.wire,8,p.word);
        auto compare=[&](int allowed) {
            Anticipated answer{};
            p.authorized=allowed;
            request_stage(&p,&answer,&decoder);
            return answer.bad;
        };
        assert(compare(code)==0);
        for(int sign:{-1,1}) {
            assert(compare(code+sign)==0);
            assert(compare(code+2*sign)==64);
        }
        repeated=compare(previous);
        assert(repeated==(std::abs(code-previous)>1 ? 64u:0u));
        return code;
    }
};

int main() {
    static_assert(sizeof(unsigned)==4 && sizeof(unsigned short)==2);
    Grants grants;
    int any=0,holds=0,align=0,step=0;
    for(int d=-26214;d<=26214;++d) {
        auto q=grants.ramp(d);
        int largest=0;
        for(int j=0;j<=20;++j) {
            // Independent rational result including the next interval's start.
            assert(q[j]==(d<0 ? -1:1)*((std::abs(d)*j+10)/20));
            if(j)largest=std::max(largest,std::abs(q[j]-q[j-1]));
        }
        any=std::max(any,largest);
        for(int j=0;j<=10;++j)if(std::abs(q[j+9]-q[j])<=2) {
            holds=std::max(holds,std::abs(d));
            step=std::max(step,largest);
            if(!j)align=std::max(align,std::abs(d));
        }
    }
    std::cout<<any<<" "<<holds<<" "<<align<<" "<<step<<"\n";
    Reports reports;
    int span,value,previous=0;
    while(std::cin>>span>>value) {
        if(!span){previous=0;continue;}
        unsigned result=0;
        int next=reports.sample(span,value,previous,result);
        std::cout<<next<<" "<<result<<"\n";
        previous=next;
    }
    return !std::cin.eof();
}
