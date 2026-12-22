// Verification results count outgoing decisions. No bitstream or physical device.
#include "monitor_bench.hpp"
using namespace e_bench;
static unsigned get16(std::istream &f) {
    unsigned char x[2]={};
    check(bool(f.read(reinterpret_cast<char *>(x),2)),"truncated count");
    return unsigned(x[0])*256+x[1];
}
static void physical(Harness &h,const char *file,const char *log) {
    std::ifstream f(file,std::ios::binary);
    std::ofstream out(log);
    check(f.good() && out.good(),"files");
    unsigned episodes=0,total=0;
    out<<"episode,slots,first,close,flags,reason,exact,differences,initial\n";
    while(f.peek()!=std::char_traits<char>::eof()) {
        unsigned n=get16(f);
        check(n>0,"zero-length history");
        h.reset();
        int first=-1,close=-1,initial=-1;
        unsigned flags=0,reason=0,errors=0;
        Stimulus s;
        for(unsigned k=0;k<n;k++) {
            frame p{};
            for(auto &q:p)check(bool(f.read(reinterpret_cast<char *>(q.data()),12)),"truncated packet");
            unsigned expect=get16(f);
            s.renew=k%60==0||k==2 ? 32 : -1;
            s.proof=k>1;
            s.test=k==1?5:-1;
            s.ack=k==49?250:-1;
            auto r=h.step(p,s);
            errors+=r.flags!=expect;
            if(r.flags && first<0) {
                first=int(k);flags=r.flags;
            }
            if(r.cause && !reason)reason=r.cause;
            if(initial<0 && r.running)initial=int(k+1);
            if(r.stop>=0 && close<0)close=int(k);
        }
        out<<episodes++<<','<<n<<','<<first<<','<<close<<','<<flags<<','<<reason<<','
           <<(errors==0)<<','<<errors<<','<<initial<<'\n';
        total+=n;
    }
    check(out.good() && f.eof(),"transfer failure");
    std::cout<<"streams "<<episodes<<"\nframes "<<total<<"\n";
}
static void trials(Harness &h) {
    h.boot();
    unsigned good=0;
    for(int i=0;i<65542;i++){
        const auto p=sample(h.slot);
        auto r=h.step(p);
        check(r.running && !r.flags && !r.cause,"tag rollover");
        good++;
    }
    // Every single-bit corruption, in either stream.
    for(unsigned k=0;k<192;k++){
        h.boot();
        auto p=sample(h.slot);invert(p,k);
        auto r=h.step(p);
        check(!r.running && r.stop==318 && (r.cause&2048),"bit flip accepted");
        auto next=h.pass();check(!next.running && next.cause==r.cause,"first cause lost");
    }
    std::cout<<"rollover "<<good<<"\nflips 192\n";
    for(unsigned mode=0;mode<15;mode++) {
        h.boot();
        auto p=sample(h.slot);
        Stimulus s;
        int expected=318;
        unsigned bit=2048;
        switch(mode) {
            case 0: std::swap(p[0],p[1]); break;
            case 1: p=sample(h.slot-1); break;
            case 2: p=sample(h.slot+1); break;
            case 3: p[0][10]=0;p[1][10]=0;seal(p);break;
            case 4: p[1][10]|=4;seal(p);break;
            case 5: p[0].fill(0);break;
            case 6: p[1].fill(255);break;
            case 7: word(p[0],0,h.slot-1);seal(p);break;
            case 8: s.echo=-1;expected=19;bit=32768;break;
            case 9: s.echo=19;expected=19;bit=32768;break;
            case 10:s.second=14;expected=16;bit=32768;break;
            case 11:s.echo=3;expected=5;bit=32768;break;
            case 12:s.proof=false;expected=0;bit=16384;break;
            case 13:s.command=false;expected=0;bit=8192;break;
            default:s.loss=167;expected=167;bit=4096;
        }
        auto q=h.step(p,s);
        if(q.stop!=expected) std::cerr<<"case "<<mode<<" stopped "<<q.stop<<'\n';
        check(q.stop==expected && !q.running && (q.cause&bit),"bad stop cycle or cause");
        s=Stimulus{};
        s.ack=0;
        for(unsigned i=0;i<55;i++){
            auto z=h.pass(s);
            check(!z.running && !h.dut.eligible && z.cause==q.cause,"rearm without test");
        }
        s.proof=false;s.test=82;
        check(!h.pass(s).running,"test low");
        s.proof=true;s.renew=-1;s.test=-1;
        check(!h.pass(s).running && !h.dut.eligible,"missing new consent");
        s.renew=3;
        check(!h.pass(s).running && h.dut.eligible,"button stuck");
        check(!h.pass(s).running,"repeated button");
        s.ack=-1;
        check(!h.pass(s).running,"button released");
        s.ack=0;
        auto z=h.pass(s);
        check(z.running && z.cause==0,"authorized restart failed");
    }
    std::cout<<"stops 15\nrestarts 15\n";
    // Force a very brief interlock loss on every clock of a live period.
    for(int i=0;i<400;i++){
        h.boot();
        Stimulus s;s.loss=i;
        auto z=h.pass(s);
        check(z.stop==i && !z.running && (z.cause&4096),"short external veto");
    }
    h.boot(false);
    Stimulus s;s.ack=200;s.loss=399;
    check(!h.pass(s).running,"veto priority");
    std::cout<<"asynchronous 400\ncoincident 1\n";
    for(int i=0;i<2;i++) {
        h.boot();s=Stimulus{};
        s.renew=i?-2:-1;
        // Last confirmed pulse at the manual acknowledgment counts as
        // period one. Held high gives exactly one additional renewal.
        for(int k=1;k<=119+i;k++){
            auto r=h.pass(s);
            check(r.running==(k<119+i),"expiry");
            if(!r.running)check(r.stop==399 && (r.cause&8192),"wrong expiry cause");
        }
    }
    std::cout<<"expiration 2\n";
    // Characterize valid but semantically stale information. One unchanging
    // unverified word every 65536 periods would carry the expected tag.
    h.boot();auto old=sample(h.slot+65536);
    check(h.step(old).running,"expected finite-tag ambiguity");
    auto f=sample(h.slot);invert(f,0);invert(f,127); // unrelated paths, both modified
    check(!h.step(f).running,"two corrupt lanes");
    std::cout<<"alias 1\n";
}
int main(int argc,char **argv) {
    try {
        Verilated::threadContextp()->threads(1);
        Harness h;
        if(argc==1)trials(h);
        else if(argc==3)physical(h,argv[1],argv[2]);
        else throw std::runtime_error("arguments");
        std::cout<<"clocks "<<h.clocks<<"\n";
        h.dut.final();return 0;
    } catch(const std::exception &e) {
        std::cerr<<e.what()<<"\n";
        return 1;
    }
}
