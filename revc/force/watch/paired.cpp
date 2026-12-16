#include "Vpaired_gate.h"
#include <array>
#include <stdexcept>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <string>
#include <vector>
#include <random>

using Gate=Vpaired_gate;
static void insist(bool ok,const char* why) {
    if(!ok)throw std::runtime_error(why);
}
static void clock_one(Gate& g) {
    g.clk=0;g.eval();
    g.clk=1;g.eval();
    g.clk=0;g.eval();
}
static void initialise(Gate& g) {
    g.stop_ok=g.rails_ok=g.support_ok=g.power_ok=g.time_ok=g.acquisition_ok=g.epoch_ok=1;
    g.test_pass=g.manual=g.cmd_valid=g.judge_valid=0;
    g.reset=1;clock_one(g);g.reset=0;clock_one(g);
    insist(!g.tested && !g.running && !g.energise,"initial condition");
}
static void ready(Gate& g,unsigned boot,int cap) {
    g.boot=boot;g.profile_limit=cap;
    g.cmd_valid=g.judge_valid=0;
    g.test_pass=g.manual=0;clock_one(g);
    g.test_pass=1;clock_one(g);
    insist(g.tested && !g.running && !g.energise,"stop test");
    g.test_pass=0;g.manual=1;clock_one(g);
    insist(!g.tested && g.running && !g.energise && !g.frame,"no bank at restart");
    g.manual=0;
}

static void present(Gate& g,unsigned i,int ch,int ce,int h,int e) {
    g.cmd_valid=1;g.cmd_boot=g.judge_boot=g.boot;
    g.judge_valid=i%10==0;g.sequence_id=i;g.through=i+10;
    g.allow_h=ch;g.allow_e=ce;g.h=h;g.e=e;
}
static void expect(Gate& g,bool permit) {
    g.eval();
    insist(g.admit==permit,"expected admission before edge");
    clock_one(g);
    insist(g.energise==permit && g.running==permit,"paired commit");
    insist(g.selected_h==(permit?g.h:0) && g.selected_e==(permit?g.e:0),"paired data");
}

static std::string replay(Gate& g,const char* path) {
    std::ifstream file(path);
    std::string name;
    unsigned length,cap,paired=0,total=0,starts=0,reversed=0,one=0;
    while(file>>name>>length>>cap) {
        initialise(g);
        ready(g,100+starts,cap);
        ++starts;
        int before=0;
        for(unsigned k=0;k<length;k+=10) {
            int ch,ce,h,e,event;
            insist(bool(file>>ch>>ce>>h>>e>>event),"slot inputs");
            if(event) {
                ++reversed;
                if(h<0 && before>0)++paired;
            }
            before=h;
            for(unsigned j=k;j<std::min(k+10,length);++j) {
                present(g,j,ch,ce,h,e);
                if(j!=k){g.allow_h=0x8000;g.allow_e=0x7fff;}
                expect(g,true);
                one+=(ch!=h)+(ce!=e);
                ++total;
            }
        }
        // No new commands on the next independently clocked boundary.
        g.cmd_valid=0;
        expect(g,false);
    }
    insist(file.eof() && starts==41,"archive count");
    return "\"cases\":"+std::to_string(starts)+",\"motor_frames\":"+std::to_string(2*total)+
        ",\"retreat\":"+std::to_string(reversed)+",\"sign_reversals\":"+std::to_string(paired)+
        ",\"one_code\":"+std::to_string(one);
}

static int damaged(Gate& g) {
    unsigned failures=0;
    for(int k=0;k<24;++k)for(int index:{0,1,9,10,19}) {
        if((k==10 || k==11) && index%10)continue;
        initialise(g);
        ready(g,10,7000);
        for(int i=0;i<index;++i) {present(g,i,145,-90,146,-91);expect(g,true);}
        present(g,index,145,-90,145,-90);
        switch(k) {
            case 0:g.stop_ok=0;break;
            case 1:g.rails_ok=0;break;
            case 2:g.support_ok=0;break;
            case 3:g.power_ok=0;break;
            case 4:g.time_ok=0;break;
            case 5:g.acquisition_ok=0;break;
            case 6:g.epoch_ok=0;break;
            case 7:g.cmd_valid=0;break;
            case 8:g.sequence_id--;break;
            case 9:g.cmd_boot--;break;
            case 10:g.judge_boot--;break;
            case 11:g.through++;break;
            case 12:g.judge_valid^=1;break;
            case 13:g.h=147;break;
            case 14:g.h=143;break;
            case 15:g.e=-88;break;
            case 16:g.e=-92;break;
            case 17:g.h=0x8000;break;
            case 18:g.e=0x7fff;break;
            case 19:g.boot++;break;
            case 20:g.profile_limit--;break;
            case 21:g.h=g.allow_h=7001;break;
            case 22:g.e=g.allow_e=-9831;break;
            case 23:g.reset=1;break;
        }
        g.eval();
        if(k<7 || k==23)insist(!g.energise,"immediate veto");
        expect(g,false);
        ++failures;
        g.reset=0;
        g.stop_ok=g.rails_ok=g.support_ok=g.power_ok=g.time_ok=g.acquisition_ok=g.epoch_ok=1;
        g.boot=11;g.profile_limit=7000;
        present(g,0,0,0,0,0);
        g.manual=1;clock_one(g);g.manual=0;clock_one(g);
        insist(!g.energise && !g.running,"no automatic resume");
        ready(g,12,7000);
        present(g,0,0,0,0,0);expect(g,true);
    }
    return int(failures);
}

static void sequencing(Gate& g) {
    initialise(g);
    g.test_pass=1;g.manual=1;
    for(int j=0;j<20;j++)clock_one(g);
    insist(!g.running && !g.tested,"button held");
    ready(g,24,9830);
    for(unsigned j=0;j<8000;++j) {
        present(g,j,9830,-9830,9829,-9830);expect(g,true);
    }
    present(g,8000,9830,-9830,9829,-9830);
    expect(g,false);
    g.cmd_valid=g.judge_valid=0;
    g.test_pass=1;clock_one(g);
    insist(!g.tested,"same session");
    g.test_pass=0;g.boot=25;clock_one(g);g.test_pass=1;clock_one(g);
    insist(g.tested,"new session");
    g.test_pass=0;g.manual=1;g.boot=26;clock_one(g);
    insist(!g.running && !g.tested,"test identity changed");
}
int main(int argc,char** argv) {
    insist(argc==2,"missing trial input");
    Gate g;
    std::string result=replay(g,argv[1]);
    int bad=damaged(g);
    sequencing(g);
    std::mt19937 rnd(27631);
    unsigned admitted=0;
    for(unsigned i=0;i<65536;++i) {
        initialise(g);ready(g,i+1,8000);
        int ah=int16_t(i),ae=int(rnd()%20001)-10000;
        int h=static_cast<int16_t>(ah+int(rnd()%5)-2);
        int e=ae+int(rnd()%5)-2;
        bool yes=std::abs(h-ah)<=1 && std::abs(h)<=8000 && std::abs(ah)<=8000 &&
                 std::abs(e-ae)<=1 && std::abs(e)<=9830 && std::abs(ae)<=9830;
        present(g,0,ah,ae,h,e);expect(g,yes);admitted+=yes;
    }
    std::cout<<"{"<<result<<",\"damaged\":"<<bad<<",\"bounds\":65536,\"admitted\":"<<admitted<<"}\n";
}
