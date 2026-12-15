// Analysis-only experiment. Use the existing three-leg switching plant on
// a supported stationary fixture. No firmware or physical I/O.
#include "../plant/motor.hpp"
#include <iostream>
#include <iomanip>
#include <vector>
#include <string>

using namespace drive;
constexpr double period=1./60000.;
constexpr int slots=2800*16;

struct Event {
    int at;
    unsigned mask;
    bool make;
    bool operator<(const Event& b) const {return at<b.at;}
};

struct Trial {
    Motor m;
    unsigned samples=0;
    int split=0,blank=0,phase=0,fault=0,hold=0;
    double dc=0.,limit=0.,budget=0.,amplitude=0.;
    double peak=0.,torque=0.,travel=0.;
    int refused=0;

    std::vector<Event> pattern(int delta) const {
        std::vector<Event> table;
        for(int k=0;k<3;++k) {
            int h=slots/4+(k==phase?delta:0);
            if(h<blank || h>slots/2-blank)throw std::logic_error("duty");
            table.push_back({h,8u<<k,false});
            table.push_back({h+blank,1u<<k,true});
            table.push_back({slots-h,1u<<k,false});
            table.push_back({slots-h+blank,8u<<k,true});
        }
        table.push_back({slots,0,false});
        std::sort(table.begin(),table.end());
        return table;
    }

    void segment(double level,int which) {
        int delta=std::lround(.75*slots*level*amplitude/dc);
        auto pulses=pattern(delta);
        double commanded=4.*delta*dc/(3.*slots);
        for(int j=0;j<hold && !refused;++j) {
            if(samples==16 && fault==2){refused=2;return;}
            if(samples==20 && fault==3)m.joint.w=1.;
            if(samples==32 && fault==6){refused=6;return;}
            double v=0.,current=0.,start=m.i[phase];
            unsigned gate=56;
            int next=0;
            for(auto ev:pulses) {
                if(ev.at>next) {
                    // Align the mesh to each actual switch. Resolve even
                    // a brief all-off interval at every refinement level.
                    bool free=((gate|(gate>>3))&7u)!=7u;
                    int count=std::max(free?split/12:1,((ev.at-next)*split+slots-1)/slots);
                    double h=period*(ev.at-next)/(slots*count);
                    for(int sub=0;sub<count;++sub) {
                        double initial=m.i[phase];
                        m.step(gate,dc,0.,h);
                        current+=h*.5*(initial+m.i[phase]);
                        v+=h*(2*m.terminal[phase]-m.terminal[(phase+1)%3]-m.terminal[(phase+2)%3])/3.;
                        peak=std::max(peak,maxabs(m.i));
                        torque=std::max(torque,std::abs(m.output_Nm));
                        travel=std::max(travel,std::abs(m.theta()));
                        // Stop the numerical excitation. Do not infer subsequent
                        // current decay, a physical trip or an energy rating.
                        if(peak>limit)refused=4;
                        else if(travel>.001)refused=3;
                        else if(m.e.total_losses()+m.field()>budget)refused=5;
                        if(refused)return;
                    }
                }
                if(ev.make)gate|=ev.mask;else gate&=~ev.mask;
                next=ev.at;
            }
            if(gate!=56)throw std::logic_error("gate sequence");
            std::cout<<which<<" "<<commanded<<" "<<start<<" "<<m.i[phase]<<" "
                <<current/period<<" "<<v/period<<"\n";
            ++samples;
        }
    }
    void run() {
        auto& p=m.p;
        double nF=0.,micro=0.;
        if(!(std::cin>>dc>>p.R>>micro>>p.Kt>>p.gear>>p.efficiency>>p.inertia>>p.wire_R
                 >>p.shunt_R>>p.switch_R>>nF>>p.diode_V>>blank>>split>>phase>>limit>>budget
                 >>amplitude>>hold>>fault))throw std::logic_error("missing experiment");
        p.L=micro*1.e-6;
        p.pole_C=nF*1.e-9;
        p.mode=Spec::CLAMP;
        p.check();
        if(split<8 || split>1024 || phase<0 || phase>2 || blank<0 || blank>500 ||
           !(dc>0 && limit>0 && budget>0 && amplitude>0) || hold<8 || hold>1000)
            throw std::logic_error("unbounded trial");
        if(fault==1)refused=1;
        int index=0;
        for(double level:{1.,-1.,.60,-.60,.82,-.82,-.71,.71,-.94,.94}) {
            if(refused)break;
            segment(level,index++);
        }
        std::cout<<"summary "<<refused<<" "<<samples<<" "<<peak<<" "<<travel<<" "
            <<m.e.winding<<" "<<m.e.total_losses()+m.field()<<" "<<torque<<" "<<m.balance(fault==3?.5*m.p.inertia:0.)<<"\n";
    }
};

int main() {
    std::cout<<std::setprecision(15);
    std::string name;
    while(std::cin>>name) {
        std::cout<<name<<"\n";
        Trial t;
        t.run();
    }
}
