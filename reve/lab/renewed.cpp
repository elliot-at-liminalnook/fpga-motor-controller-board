// Drive all observable pins. Zero authority enters on reset.
// Read rising-edge data after falling-edge launches over the actual renewal bus.
#include "Ve_renewed.h"
#include <algorithm>
#include <fstream>
#include <iostream>
#include <string>
#include <stdexcept>
#include <cstdint>

static void check(bool valid,const char *s){ if(!valid)throw std::runtime_error(s); }
static int bit(const std::string &v,int at,bool least=false) {
    int off=least?(at&~7)+7-(at&7):at;
    char c=v.at(off/4);
    int n=c>='a'?10+c-'a':c-'0';
    check(n>=0 && n<16,"stimulus");
    return n>>(3-off%4)&1;
}
int main(int argc,char **argv){
    check(argc==3,"input");
    std::ifstream in(argv[1]);
    std::ofstream out(argv[2]);
    check(in && out,"files");
    Ve_renewed core;
    std::uint64_t levels=0;
    int id,n,loss,halt,revoke,trip,manual;
    std::string packet,reference,raw;
    while(in>>id>>n>>loss>>halt>>revoke>>trip>>manual>>reference){
        core.clk=0;core.reset=1;core.hard_ok=0;
        core.incoming=0;core.serial_id=0;core.qualified=0;
        core.identity=0;core.idle=0;core.offer=0;core.rx=0;
        for(int s=0;s<8;s++){
            core.clk=s&1;core.eval();++levels;
            check(!core.permit,"reset");
        }
        core.reset=0;
        int time=0,first=-1,off=-1,votes=0,last=-1,changed=0;
        for(int epoch=0;epoch<n;epoch++){
            check(bool(in>>packet) && packet.size()==96,"renewal");
            int begin=-1,end=-1,bit_at=-1,accepted=-1,c=0;
            int base=time,sent=0,received=0;
            bool was_high=0;
            for(int slot=0;slot<60;slot++){
                int marker,expected;
                check(bool(in>>marker>>expected>>raw) && raw.size()==48,"observation");
                int j=60*epoch+slot;
                int t=0;
                for(;t<=401;t++){
                    core.clk=0;
                    core.consent=(time!=revoke);core.qualified=(time!=loss);
                    core.ack=(j==123 && t>=250 && manual);
                    core.proof=j>61;core.test_start=j==61 && t==5;
                    core.hard_ok=(time!=halt);
                    core.marker=(t>=marker && t<marker+3);
                    core.driving=t>=120 && t<312?bit(raw,(t-120)/2):0;
                    core.watching=t>=120 && t<312?bit(raw,96+(t-120)/2):0;
                    if(!core.selected_n){
                        if(begin<0){begin=time;bit_at=0;}
                        if(was_high && !core.shift_clock){++bit_at;++received;}
                        if(core.shift_clock && !was_high)++sent;
                        was_high=core.shift_clock;
                        check(bit_at>=0 && bit_at<=384,"bit index");
                        core.serial_id=bit_at<192?bit(reference,bit_at,true):0;
                        core.incoming=bit_at<384?bit(packet,bit_at,true):0;
                    }else if(begin>=0 && end<0)end=time;
                    core.eval();++levels;
                    check(core.ss_n==(t<120 || t>=313),"select displacement");
                    check(core.sclk==(t>=120 && t<312 && t%2),"sensor clock");
                    if(core.renew_seen){
                        check(t==0 && slot==0 && epoch>0,"asynchronous permission");
                        accepted=time;++votes;last=time;
                    }
                    if(time==halt)check(!core.permit,"hard veto lost");
                    core.clk=1;core.eval();++levels;
                    if(core.permit && first==-1)first=time;
                    if(first>=0 && !core.permit && off<0)off=time;
                    check(!core.permit || off<0,"unexpected restart");
                    if(core.permit){
                        check(last>=0 && time-last<47992,"stale permission");
                        ++c;
                    }
                    if(j==trip && t>=318)check(!core.permit,"missed observed fault");
                    ++time;
                    if(core.trigger)break;
                }
                check(t+1==expected,"observation length");
                if(t!=399)++changed;
            }
            check(sent==384 && received==384 && end-begin==1537,"partial word");
            out<<id<<","<<epoch<<","<<base<<","<<time<<","<<begin-base<<","<<end-base
               <<","<<accepted<<","<<first<<","<<off<<","<<last<<","<<votes
               <<","<<int(core.lost)<<","<<int(core.reason)<<","<<c<<","<<changed<<"\n";
        }
    }
    check(in.eof() && out,"output");
    std::cout<<"checked "<<levels<<"\n";
}
