// Identical drive pins to a recorder-equipped voter and a voter without a recorder.
#include "Ve_scope.h"
#include <iostream>
#include <string>
#include <array>
#include <stdexcept>
#include <fstream>
#include <cstdint>

static void need(bool pass,const char* reason) {
    if(!pass)throw std::runtime_error(reason);
}
static int bit(const std::string &v,int at) {
    char c=v.at(at/4);
    int n=c>='a'?10+c-'a':c-'0';
    need(n>=0 && n<16,"bad stimulus");
    return n>>(3-(at%4))&1;
}

int main(int argc,char **argv) {
    if(argc!=3)return 1;
    std::ifstream in(argv[1]);
    std::ofstream record(argv[2]);
    need(in && record,"file access");
    Ve_scope core;
    int reset,offer,idle,command,test,proof,ack,renew,hard,echo;
    std::string packet,request,boot;
    std::uint64_t edges=0;
    auto check=[&](){core.eval();need(!core.disagreement,"diagnostic changed guard");edges++;};
    while(in>>reset>>boot>>packet>>request>>offer>>idle>>command>>test>>proof>>ack>>renew>>hard>>echo) {
        need(packet.size()==48 && request.size()==24 && boot.size()==8,"record sizes");
        if(reset) {
            core.reset=1;core.hard_ok=0;
            for(int k=0;k<4;k++) {
                core.clk=0;check();core.clk=1;check();
            }
            need(!core.permit,"reset inhibition");
        }
        core.reset=0;
        core.offer=offer;core.idle=idle;core.consent=command;core.proof=proof;
        int received=0,observed=0,flags=-1,why=-1,start=-1,active=-1,allowed=-1;
        std::string response;
        int nibble=0;
        for(int t=0;t<400;t++) {
            core.clk=0;
            core.marker=echo>=0 && t>=echo && t<echo+3;
            core.hard_ok=t!=hard;
            core.identity=t<32?bit(boot,t):0;
            core.ack=ack && t>=250;
            core.test_start=test && t==5;
            core.renew=renew && t==32;
            core.rx=(t>=16 && t<112)?bit(request,t-16):0;
            if(t>=120 && t<312) {
                const int k=(t-120)/2;
                core.driving=bit(packet,k);
                core.watching=bit(packet,96+k);
            } else {
                // Activity on unselected input lines must not corrupt the history.
                core.driving=(t&1);
                core.watching=!(t&1);
            }
            check();
            if(t==0)start=core.permit;
            need(core.ss_n==(t<120 || t>=313),"select phase");
            need(core.sclk==(t>=120 && t<312 && (t&1)),"bus clock");
            if(core.sample){
                need(t==318,"sampling point");flags=core.flags;
            }
            if(t==328) {
                why=core.reason;
                active=core.permit;
                allowed=core.eligible;
            }
            if(core.valid) {
                need(t==24+received && t<312,"reply format");
                nibble=nibble*2+core.tx;
                if(++received%4==0){
                    response.push_back("0123456789abcdef"[nibble]);nibble=0;
                }
            } else need(!core.tx,"unmarked transmission");
            core.clk=1;check();observed+=core.permit;
        }
        need((received==288 || !received) && flags>=0 && why>=0,"incomplete period");
        record<<start<<" "<<active<<" "<<allowed<<" "<<flags<<" "<<why<<" "<<(int)core.permit
              <<" "<<observed<<" "<<(received?response:"-")<<"\n";
    }
    need(in.eof() && edges,"missing slots");
    std::cout<<"observations "<<edges<<"\n";
}
