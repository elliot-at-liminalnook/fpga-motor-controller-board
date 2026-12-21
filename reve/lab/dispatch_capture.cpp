// Render an instruction workload from physical trajectories. The control code
// sees encoder bytes, ADC sums and a bounded command only. The two physical
// paths evolve separately. Save all four arguments before each selected call.
#include "slots.cpp"
#include "dispatch_case.h"
#include <cstdio>
#include <unistd.h>
#include <memory>
#include <array>

namespace capture {
using namespace slots;
struct Close { void operator()(FILE *f)const{std::fclose(f);} };
using File=std::unique_ptr<FILE,Close>;

template<class T>
void copy(std::FILE *f,const T &v) {
    static_assert(std::is_trivially_copyable_v<T>);
    need(std::fwrite(&v,sizeof(v),1,f)==1,"short write");
}

struct Tape {
    AxisConfig image{};
    EMachine full{},divided{};
    std::FILE *file=nullptr;
    bool take=false;
    int calls=0;
    void record(const AxisCall &word,EMachine &state,AxisReport &after,bool good=true) {
        if(take) {
            copy(file,image);copy(file,word);copy(file,state);copy(file,after);
        }
        snapshot(&image,&word,&state,&after);
        if(good)need(!after.status,"replay refused");
        else need(after.status && state.fault && !after.result.valid,"fault failed");
        if(take) {
            copy(file,state);copy(file,after);calls++;
        }
    }
    void refusal(const AxisCall &intent) {
        AxisCall damaged=intent;
        AxisReport scratch{};
        for(unsigned i=0;i<6;i++) {
            EMachine test=divided;
            damaged=intent;
            if(i==0)damaged.m.permit=0;
            if(i==1)damaged.m.current.clip|=1u;
            if(i==2)damaged.m.command=900.f;
            if(i==3)++damaged.m.sequence;
            if(i==4)damaged.slot=2;
            if(i==5)damaged.m.now+=50u;
            record(damaged,test,scratch,false);
            unsigned first=test.fault;
            record(intent,test,scratch,false);
            need(test.fault==first,"unrequested recovery");
        }
    }
    void test(unsigned i,unsigned now,const EAngleArrival &enc,const double *cmd,
             const Point *curve,State &fast,Runner &slow,bool negative) {
        Feedback scratch{};
        Record block{},pulses{};
        Extra extra{};
        auto regular=[this](auto... args){return e_regulate(args...,&image.p.gains);};
        need(!slow.row(i,&enc,curve,cmd,now,block,scratch,regular),"slow trajectory");
        need(!fast.row(i,&enc,curve,cmd,now,pulses,extra),"fast trajectory");
        AxisCall in{};
        in.m.now=now;in.m.sequence=i+1u;in.m.permit=1;
        in.m.command=float(cmd[0]);in.m.supply=float(cmd[1]);
        in.m.reading=enc;
        // The three-deep capture retains every word through this comparison.
        in.task=ECASE_BLOCK;
        slow.front.prepare(i,image.p.cycle.cal,in.m.current);
        AxisReport q{};
        record(in,full,q);
        need(q.result.valid==3 && q.result.q==block.read_q,"block observation");
        for(int j=0;j<3;j++)for(int k=0;k<3;k++)
            need(q.result.widths[j][k]==scratch.sent[j][k],"block duty");
        in.task=ECASE_ANGLE;
        fast.core.front.prepare(i,image.p.cycle.cal,in.m.current);
        AxisReport obs{};
        record(in,divided,obs);
        need(!obs.result.valid,"angle issued a duty");
        for(unsigned j=0;j<3;j++) {
            in.task=ECASE_STEP;in.slot=j;
            fast.meter(int(3*i+j)-int(fast.tuning.wait)-1,in.m.current);
            if(!j && negative)refusal(in);
            AxisReport slot{};
            record(in,divided,slot);
            need(slot.result.valid==1 && slot.result.q==extra.amps[j] &&
                 slot.result.turn==extra.speed[j],"fast current");
            for(int k=0;k<3;k++) {
                need(divided.pending.width[j][k]==pulses.counts[j][k],"carrier duty");
                need(slot.result.widths[0][k]>=112 && slot.result.widths[0][k]<=1288,
                     "pulse guard");
            }
        }
        for(int k=0;k<3;k++)need(divided.error[k].carry==fast.core.errors[k].carry,"carry");
        if(take) {
            // Additional measured cost of preprocessing 25 x 3 words.
            for(int m=0;m<2;m++) {
                AxisCall batch{};
                batch.task=m?ECASE_MAPPED:ECASE_RAW;
                for(unsigned j=0;j<25;j++)for(unsigned k=0;k<3;k++)
                    batch.raw[j][k]=2048+fast.core.front.block[i%3][j].adc[k];
                AxisReport a{};
                record(batch,divided,a);
                need(a.reduced.taken==25,"incomplete batch");
            }
        }
    }
};

std::array<unsigned,6> layout() {
    return {0x414d3445u,0,sizeof(AxisConfig),sizeof(AxisCall),sizeof(EMachine),sizeof(AxisReport)};
}
}

extern "C" int trial(const double *model,int cols,const ETracker *g,const EAngleArrival *arrival,
              const double *truth,const double *,const double *requests,int n,int prep,
              unsigned clock,std::uint64_t seed,int failure,int start,double *,int,double *,int,
              const double *choice,int fields,const double *driver,int variables,double *,int,
              const double *knobs,int length,const double *slow,const int *selected,int fd,int first) {
    using namespace capture;
    if(cols!=int(sizeof(Settings)/sizeof(double)) || variables!=int(sizeof(Configuration)/sizeof(double)) ||
       prep<20 || n<=0 || n>30000 || fields<19 || fields>E_LOOK+19 || failure!=0 ||
       length!=int(sizeof(Tuning)/sizeof(double)))return -2;
    try {
        File file(fdopen(dup(fd),"ab"));
        need(file!=nullptr,"no file");
        if(first)copy(file.get(),layout());
        Configuration q{};
        Settings w{};
        Tuning policy{};
        std::memcpy(&q,driver,sizeof(q));std::memcpy(&w,model,sizeof(w));std::memcpy(&policy,knobs,sizeof(policy));
        Choice plan;
        need(plan.prepare(choice,fields,q),"profile");
        State fast(plan,w,*g,q,seed,failure,start,policy);
        Runner block(plan,w,*g,q,seed,failure,start);
        for(int i=0;i<prep;i++) {
            EEstimate y;
            unsigned code=e_track(g,&block.memory.shaft,&arrival[i],clock+50u*i,block.local.back,&y);
            need(!code || code==ET_WARM,"tracker warmup");
        }
        fast.core.memory=block.memory;
        Tape tape{};
        tape.image.p={block.local,plan.motion,plan.prediction,plan.init,plan.heading,
                    {float(slow[0]),float(slow[1]),float(slow[2]),unsigned(slow[3])},
                    fast.tuning,plan.time,plan.model};
        for(unsigned j=0;j<3;++j)for(int k=0;k<4096;k++)
            tape.image.codes.delta[j][k]=(k<3 || k>4093)?-32768:(k-2048)/131;
        need(e_map_ok(&tape.image.codes),"linear table");
        tape.file=file.get();tape.full.node=tape.divided.node=block.memory;
        for(int i=0;i<n;i++) {
            Point curve[lattice+3];
            std::memcpy(curve,truth+5*lattice*i,sizeof(curve));
            tape.take=selected[i]!=0;
            tape.test(unsigned(i),clock+50u*(i+prep),arrival[i+prep],requests+4*i,curve,
                      fast,block,selected[i]==2);
        }
        need(!std::fflush(file.get()),"file error");
        return tape.calls;
    } catch(const std::exception &e){
        std::fprintf(stderr,"Dispatch comparison failed: %s\n",e.what());
        return -1;
    }
}
