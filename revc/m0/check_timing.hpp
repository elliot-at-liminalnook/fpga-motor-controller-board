// Split the report and edge calculations. A clocked fixture supplies
// register snapshots. It models neither interrupts nor a real peripheral.
#pragma once
#include "processor.hpp"
#include "report_stage.c"
#include "edge_stage.c"
#include <algorithm>
#include <fstream>

struct StageCPU: WitnessCPU {
    explicit StageCPU(const char* binary):WitnessCPU(binary) {}
    template<class In,class Out,class Context,class F>
    Out run(const In& i,const Context& c,F function) {
        ok(uc_mem_write(u,frame,&i,sizeof(i)));
        ok(uc_mem_write(u,config,&c,sizeof(c)));
        Out expected{},actual{};
        function(&i,&expected,&c);
        ok(uc_mem_write(u,answer,&actual,sizeof(actual)));
        put(UC_ARM_REG_R0,frame);put(UC_ARM_REG_R1,answer);put(UC_ARM_REG_R2,config);
        put(UC_ARM_REG_SP,stack);put(UC_ARM_REG_LR,done|1);
        costs={};
        ok(uc_emu_start(u,code|1,done,0,12000));
        unsigned pc,sp;
        ok(uc_reg_read(u,UC_ARM_REG_PC,&pc));
        ok(uc_reg_read(u,UC_ARM_REG_SP,&sp));
        if(pc!=done || sp!=stack || !costs.n || costs.invalid || costs.next==done)
            throw std::runtime_error("stage did not finish");
        ++costs.redirect;
        ok(uc_mem_read(u,answer,&actual,sizeof(actual)));
        if(std::memcmp(&expected,&actual,sizeof(expected)))throw std::runtime_error("stage mismatch");
        return actual;
    }
};

struct PhaseCheck {
    StageCPU first{"report.text"},last{"edges.text"};
    TagSetup cfg{};
    double jitter_ns=0.;
    int change_ppm=0;
    std::string issue;
    void begin(Controller& c) {
        cfg.session=0x59b1u;
        for(unsigned j=0;j<256;++j) {
            unsigned x=j<<8;
            for(int k=0;k<8;k++)x=((x<<1)^((x&32768u)?0x3d65u:0))&65535;
            cfg.table[j]=static_cast<unsigned short>(x);
        }
        c.cfg.session=cfg.session;
        std::copy_n(cfg.table,256,c.cfg.polynomial);
        require(bool(std::cin>>jitter_ns>>change_ppm>>issue) && jitter_ns>=0 && jitter_ns<=300 &&
                std::abs(change_ppm)<=20000,"staged input");
    }
    static unsigned step(unsigned k) {
        k^=k<<13;k^=k>>17;k^=k<<5;
        return k*2654435761u;
    }
    // Give the controller a synthetic balanced pre-arm command, only
    // at k=0. Later words come from the executed report generator.
    void idle(PulsePacket& p) const {
        unsigned target=2u*(700-9);
        p.word[2]=2048;
        p.word[3]=static_cast<unsigned short>(8u*16u+(target<<8));
        p.word[4]=static_cast<unsigned short>((target>>8)|(target<<4));
        p.word[5]=static_cast<unsigned short>(target|0xa000u);
        unsigned crc=cfg.session;
        for(int i=0;i<6;i++)for(int b=0;b<2;b++) {
            unsigned value=(unsigned(p.word[i])>>(8*b))&255u;
            crc=((crc&255u)<<8)^cfg.table[(crc>>8)^value];
        }
        p.word[6]=static_cast<unsigned short>(crc);
    }

    void inspect(Circuit& rig,unsigned k,const std::vector<Circuit::Event>& events,
                 unsigned start,double period,double phase,const std::string& fault) {
        auto& control=rig.ctrl;
        auto& record=control.observe;
        for(auto& v:record)v=0;
        if(!rig.active)return;
        bool injected=k>=start;
        const auto current=injected ? issue:"clean";
        int64_t interval=std::llround(period*1e6);
        int64_t delta=std::llround(period*change_ppm);
        auto base=[&](int j) {
            return std::llround(phase*1e6)+int64_t(j)*interval+std::max(0,j-int(start))*delta;
        };
        auto select=[&](int j) {
            // Reproducible full-scale and intermediate displacements.
            int off=int(step(unsigned(j)+411u)%17u)-8;
            int64_t error=std::llround(jitter_ns*period*off*2.5);
            auto t=base(j)+error;
            int64_t tick=t/1000000-(t%1000000<0);
            return unsigned(tick)+0xfff00000u+2;
        };
        PulsePacket p{};
        p.now=select(int(k));p.previous=select(int(k)-1);p.older=select(int(k)-32);
        p.received=7;
        p.elapsed=unsigned(std::ceil(1808.*period/8400.+8.))+2;
        p.sequence=k;
        if(!k)idle(p);
        else std::copy_n(control.next.wire,7,p.word);
        if(injected) {
            if(fault=="word")p.word[3]^=0x4000;
            if(fault=="short")p.received=6;
            if(fault=="status")p.status=1;
            if(fault=="skip")++p.sequence;
        }
        if(current=="late")p.elapsed=873;
        if(current=="early")p.elapsed=799;
        if(current=="latest")p.elapsed=872;
        if(current=="earliest")p.elapsed=800;
        if(current=="stale")p.previous=p.now;
        if(current=="history")p.older=p.previous;
        if(current=="empty")p.received=0;
        if(current=="header")p.word[5]^=0x1000;
        if(!k && issue=="first")p.received=0;
        if(current=="six") {p.word[2]^=0x2043;p.word[6]^=65u;}
        auto setup=cfg;
        if(current=="session")setup.session^=1u;
        if(current=="zero")setup.session=0;
        auto wanted=first.run<PulsePacket,Anticipated>(p,setup,report_stage);
        EdgeBank bank{};
        bank.sequence=k;
        for(auto& e:events) {
            if(e.t>=frame_s/3)break;
            bool rise=e.type==Circuit::CLOSE;
            if(!rise && e.type!=Circuit::OPEN)continue;
            for(unsigned n=0;n<3;n++)if(e.word==(1u<<n)) {
                double offset=e.t*(interval+(injected?delta:0))/(frame_s*1e6);
                // Synchronizer delay shared with select plus relative
                // counter alignment differences of -2, 0 and +2 ticks.
                unsigned at=unsigned(std::floor(base(int(k))/1e6+offset))+0xfff00000u+2*n;
                (rise?bank.rise:bank.fall)[n]=static_cast<unsigned short>(at);
                bank.flags|=1u<<(n+(rise?0:3));
            }
        }
        if(injected && fault=="missing")bank.flags&=~1u;
        if(injected && fault=="swap") {
            std::swap(bank.rise[0],bank.rise[1]);
            std::swap(bank.fall[0],bank.fall[1]);
        }
        if(current=="shifted") {bank.rise[1]+=60;bank.fall[1]+=60;}
        if(current=="overwrite")bank.rise[0]+=unsigned(std::round(period/3.));
        if(current=="absent")bank.flags&=~16u;
        if(current=="old")--bank.sequence;
        if(current=="reversed")std::swap(bank.rise[0],bank.fall[0]);
        auto result=last.run<EdgeBank,CaptureDecision>(bank,wanted,edge_stage);
        record[0]=int(p.now-p.previous);
        record[1]=int(p.now-p.older);
        record[2]=int(bank.flags);
        record[3]=int(p.elapsed);
        record[4]=wanted.report_u;
        record[5]=wanted.report_v;
        record[6]=int(result.bad);
        record[7]=int(result.largest);
        record[8]=int(result.displacement);
        record[9]=int(first.costs.busy());
        record[10]=int(first.costs.words);
        record[11]=int(last.costs.busy());
        record[12]=int(last.costs.words);
        for(unsigned n=0;n<3;n++) {
            record[13+n]=int((bank.rise[n]-p.now)&65535u);
            record[16+n]=int((bank.fall[n]-p.now)&65535u);
        }
        for(unsigned n=0;n<7;n++)record[19+n]=int(p.word[n]);
    }
};
