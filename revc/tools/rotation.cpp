// Exact electrical revolutions on two counter-rotating dynamometers.
#include "../plant/lab.hpp"
#include <iostream>
#include <iomanip>
using namespace bench;
struct Window {
    double sum_q=0.,sum_d=0.,sum_q2=0.,sum_power=0.,peak=0.,lo=1e10,hi=-1e10;
    double seen_q=0.,seen_d=0.,ref_q=0.,ref_d=0.,word=0.,cmd=0.,position=0.,ref_angle=0.;
    int samples=0;
    void add(const Lab& lab,int a,int j) {
        auto& w=lab.mean[a];
        sum_q+=w.q;
        sum_d+=w.d;
        sum_q2+=w.squares;
        sum_power+=w.dc*lab.vbus;
        peak=std::max(peak,w.phase);
        lo=std::min(lo,w.lo);
        hi=std::max(hi,w.hi);
        if (lab.m.sample) {
            if (j!=lab.m.epoch) throw std::logic_error("window alignment");
            seen_q=lab.sampled_q[a]; seen_d=lab.sampled_d[a];
            word=word_amp(int16_t(observed(lab.m,10+a)));
            cmd=lab.last_accepted[a];
            ref_q=w.q;ref_d=w.d;
            position=observed(lab.m,5*a+3)*drive::tau/65536.;
            ref_angle=lab.motor[a].theta()*lab.motor[a].p.poles;
            ++samples;
        }
    }
    void print(std::string name,int j,int a,int tick,unsigned state) const {
        if(samples!=1) throw std::logic_error("missing sample");
        const double n=ticks_per_period;
        std::cout<<"P "<<name<<" "<<a<<" "<<j<<" "<<tick<<" "<<state
            <<" "<<sum_q/n<<" "<<sum_d/n<<" "<<sum_q2/n<<" "<<sum_power/n<<" "<<peak
            <<" "<<lo<<" "<<hi<<" "<<seen_q<<" "<<seen_d<<" "<<ref_q<<" "<<ref_d
            <<" "<<word<<" "<<cmd<<" "<<position<<" "<<ref_angle<<"\n";
    }
};
void run(std::string name) {
    Lab x;
    int warm,periods,laps;
    double A,B,angle,uH,R,noise,gain,bias;
    if(!(std::cin>>warm>>periods>>laps>>A>>B>>angle>>x.vbus>>x.substeps>>uH>>R>>noise>>gain>>bias))
        throw std::logic_error("input");
    if(warm<2000 || periods<100 || laps<1 || uH<=0. || R<=0.) throw std::logic_error("case");
    x.noise=noise;
    x.pcb.shaped=true;
    for (auto& m:x.motor) {
        m.p.mode=drive::Spec::DYNO;
        m.p.wire_R=.001;
        m.p.L=uH*1.e-6;
        m.p.R=R;
    }
    for(int a=0;a<2;a++) {
        x.gain[3*a]=gain;
        x.offset_A[3*a]=bias;
    }
    x.preamble(3,angle*pi/180.);
    int cycles=periods*laps;
    Input in;
    Window window[2];
    int start=-1,miss=-1;
    double omega=drive::tau/(x.motor[0].p.gear*x.motor[0].p.poles*periods*ticks_per_period*tick_s);
    for(int k=0;k<warm*36+(cycles+3)*ticks_per_period;k++){
        in.writes=k%(250*36)==0 ? 3:0;
        in.amps[0]=k<500*36?0.:A;
        in.amps[1]=k<500*36?0.:B;
        double w=omega*std::clamp((k*tick_s-.0005)/.0015,0.,1.);
        x.motor[0].joint.w=w;
        x.motor[1].joint.w=-w;
        x.step(in);
        if(k>=warm*36 && (x.m.live!=3 || !x.pcb.GRANTED) && miss<0) miss=k;
        if(start<0 && k>=warm*36 && x.m.epoch==0) start=k;
        if(start<0 || k<start) continue;
        int j=(k-start)%ticks_per_period;
        int cycle=(k-start)/ticks_per_period;
        for(int a=0;a<2;a++) {
            window[a].add(x,a,j);
            if(j==ticks_per_period-1) {
                window[a].print(name,cycle,a,k,unsigned(x.m.live));
                window[a]=Window{};
            }
        }
        if(j==ticks_per_period-1 && cycle==cycles-1) {
            std::cout<<"E "<<name<<" "<<start<<" "<<omega<<" "<<miss<<" "<<x.over
                <<" "<<unsigned(x.pcb.GRANTED)<<" "<<unsigned(x.m.feedback_ok)<<"\n";
            return;
        }
    }
    throw std::logic_error("no timing");
}
int main() {
    std::cout<<std::setprecision(13);
    std::string name;
    while(std::cin>>name) {run(name);std::cout.flush();}
    return 0;
}
