#include "../plant/trial.hpp"
#include <iostream>
#include <memory>
#ifdef COUPLED
#include "../plant/coupled.hpp"
#endif
using namespace bench;
int main(int argc,char** argv) {
    Verilated::commandArgs(argc,argv);
    if (argc!=5) throw std::invalid_argument("parameters cycles events detail");
    Config parameters(argv[1]);
    std::ofstream cycles(argv[2]), events(argv[3]), detail(argv[4]);
    if(!cycles || !events || !detail) throw std::runtime_error("trial paths");
    cycles<<std::setprecision(12);
    detail<<std::setprecision(9);
    Lab x;
    Schedule schedule(parameters,x);
    Input in;
    x.preamble(schedule.mask,schedule.angle);
#ifdef COUPLED
    Coupled partner;
    x.cosim=&partner;
#endif
    cycles<<"end_tick,permission,stage,live,feedback,lease,board_V";
    Span::header(cycles,"a"); Span::header(cycles,"b");
    cycles<<"\n";
    events<<"tick,stage,granted,live,feedback,lease,pair_fault,watchdogs,trip_ok,index,illegal,crc,disagree,"
            "rail,excess,switching,commanding,stop,request\n";
    detail<<"tick,raw,power,vbus,A_U,A_V,A_W,A_q,A_qsample,A_pos,A_w,B_q,B_pos,B_w,command_A,command_B,"
            "live,feedback,granted,SD,encoder_A,ssiA,scan,sample,shunt_AU_mV,read_AU,pole_AU_V\n";
    uint64_t prev=~uint64_t(0);
    unsigned active=0,permitted=0,last_activity[2]{},last_cmd[2]{};
    for(int k=0;k<schedule.periods;k++) {
        Span counters[2];
        for(int j=0;j<ticks_per_period;j++) {
            schedule.apply(x,in);
            x.step(in);
            unsigned time=x.now-1;
            for(int a=0;a<2;a++) {
                counters[a].see(x.mean[a]);
                if((x.power_switch>>(6*a))&63) {
                    last_activity[a]=time;
                    active|=1<<a;
                }
                if((x.cmd>>(6*a))&63) last_cmd[a]=time;
            }
            if(x.pcb.GRANTED) ++permitted;
            auto& m=x.m; auto& b=x.pcb;
            unsigned watch=unsigned(b.A_WD_OK)+2u*unsigned(b.B_WD_OK);
            unsigned contacts=unsigned(b.A_CLOSED)+2u*unsigned(b.B_CLOSED);
            uint64_t code=0;
            for(auto value:{uint64_t(m.stage),uint64_t(b.GRANTED),uint64_t(m.live),uint64_t(m.feedback_ok),
                        uint64_t(m.lease),uint64_t(m.pair_fault),uint64_t(watch),uint64_t(x.branches),
                        uint64_t(m.index_error),uint64_t(m.illegal),uint64_t(m.frame_error),uint64_t(m.disagree),
                        uint64_t(contacts),uint64_t(b.ARM_REQ)}) code=(code<<3)|value;
            code=(code<<12)|(unsigned(m.rail)<<6)|m.excess;
            if (code!=prev) {
                events<<time<<','<<+m.stage<<','<<b.GRANTED<<','<<+m.live<<','<<+m.feedback_ok<<','
                      <<+m.lease<<','<<+m.pair_fault<<','<<watch<<','<<x.branches<<','<<+m.index_error
                      <<','<<+m.illegal<<','<<+m.frame_error<<','<<+m.disagree<<','<<+m.rail<<','<<+m.excess
                      <<','<<x.power_switch<<','<<x.cmd<<','<<contacts<<','<<b.ARM_REQ<<'\n';
                prev=code;
            }
            if(schedule.reference>0 && int(time)>=schedule.alter && int(time)<schedule.alter+schedule.reference) {
                const auto& a=x.motor[0]; const auto& y=x.motor[1];
                detail<<time<<','<<x.cmd<<','<<x.power_switch<<','<<x.vbus<<','<<a.i[0]<<','<<a.i[1]
                      <<','<<a.i[2]<<','<<a.iq<<','<<x.sampled_q[0]<<','<<a.joint.q<<','<<a.joint.w
                      <<','<<y.iq<<','<<y.joint.q<<','<<y.joint.w<<','<<in.amps[0]<<','<<in.amps[1]
                      <<','<<+m.live<<','<<+m.feedback_ok<<','<<b.GRANTED<<','<<bool(b.wire_sd&pins::AU_SD)
                      <<','<<b.enc[0].ab<<','<<bool(m.pin_out&pins::A_SSI)<<','<<+m.scan_ready<<','<<+m.sample
                      <<','<<b.sensor_mv[0]<<','<<x.last_sensor[0]<<','<<a.caps.v[0]<<'\n';
            }
        }
        cycles<<x.now<<','<<x.pcb.GRANTED<<','<<+x.m.stage<<','<<+x.m.live<<','<<+x.m.feedback_ok
              <<','<<+x.m.lease<<','<<x.vbus;
        for(int a=0;a<2;a++) counters[a].write(cycles,x,a,in);
        cycles<<'\n';
    }
    std::ostream& summary=std::cerr;
    summary<<"{\"ticks\":"<<x.now<<",\"first_pwm\":"<<x.first_pulse
           <<",\"active_mask\":"<<active<<",\"granted_ticks\":"<<permitted
           <<",\"first_overcurrent\":"<<x.over<<",\"first_event_applied\":"<<int(schedule.changed)
           <<",\"last_gate_tick\":["<<last_cmd[0]<<","<<last_cmd[1]<<"],\"last_switch_tick\":["
           <<last_activity[0]<<","<<last_activity[1]<<"]}\n";
    if(!cycles.flush() || !events.flush() || !detail.flush())
        throw std::runtime_error("short results");
#ifdef COUPLED
    partner.finish();
#endif
}
