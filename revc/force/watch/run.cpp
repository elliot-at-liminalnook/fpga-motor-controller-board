// Cross-check every state transition of the independent arm policy.
// Some deliberately invalid inputs must shut down and stay latched.
#include "execute.hpp"
#include "trace_cost.hpp"
#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <iomanip>
#include <cmath>

static void need(bool b) {
    if(!b)throw std::logic_error("arm policy test");
}

static Mandate get() {
    Mandate p{};
    std::cin>>p.session>>p.key>>p.length>>p.duration>>p.cruise>>p.reaction
            >>p.progress>>p.contact_code>>p.distance>>p.retreat>>p.frequency>>p.upper_amp
            >>p.h0>>p.he0>>p.e0>>p.g0>>p.g1;
    need(std::cin.good() && valid_mandate(&p));
    return p;
}

static Reading changed(Reading a,unsigned i) {
    switch(i) {
        case 0: a.session^=2;break;
        case 1: a.key^=1;break;
        case 2: a.slot+=1;break;
        case 3: a.expires=a.slot;break;
        case 4: a.expires=a.slot+5;break;
        case 5: a.joint_id--;break;
        case 6: a.hand_id--;break;
        case 7: a.h|=65536;break;
        case 8: a.e=10000;break;
        case 9: a.force=1001;break;
        default: a.presence^=1u<<(i-10u);break;
    }
    return a;
}

static void run(Cortex& chip,TraceCost& timer,const std::string& label) {
    const auto p=get();
    chip.setup(p);
    PolicyState m{};
    for(unsigned j=0;j<p.length;j++) {
        Reading s{p.session,p.key,j,std::min((j&~1u)+2u,p.length),31u,j,j+1u,0,0,0};
        int ch=0,ce=0;
        unsigned phase=0,bad=0;
        std::cin>>s.h>>s.e>>s.force>>ch>>ce>>phase>>bad;
        need(std::cin.good());
        PolicyState prior=m;
        Predicted y{};
        auto cost=timer.finish(chip.compare(p,s,m,y));
        need(y.stop==bad && y.retreat==phase && y.through==(bad?0u:j*10u+10u));
        need(y.shoulder==ch && y.elbow==ce);
        unsigned expensive=0;
        for(unsigned z=0;!bad && z<15;++z) {
            Predicted v{};
            auto b=changed(s,z);
            PolicyState x=prior;
            if(j==1u || j%111u==37u) {
                auto cycles=timer.finish(chip.compare(p,b,x,v));
                expensive=std::max(expensive,cycles.busy);
            } else evaluate_policy(&p,&b,&x,&v);
            need(v.stop && !v.through && !v.shoulder && !v.elbow);
            // An apparently fresh delivery cannot reset a latched failure.
            auto first=v.stop;
            evaluate_policy(&p,&s,&x,&v);
            need(first==v.stop && x.slot==j && !v.through && !v.shoulder && !v.elbow);
        }
        std::cout<<label<<" "<<j<<" "<<cost.instructions<<" "<<cost.nominal<<" "<<cost.busy
                 <<" "<<expensive;
        // Perturb one word at one instant. Leave all previous words, the
        // policy state and contact history fixed for a paired sensitivity.
        for(unsigned z=0;z<6;++z) {
            auto b=s;
            if(!bad && j) {
                if(z<2)b.h=(b.h+(z?1u:65535u))&65535u;
                else if(z<4)b.e=(b.e+(z&1?1u:65535u))&65535u;
                else if(z==4)b.force=b.force?b.force-1:0;
                else b.force=std::min(1000u,b.force+1u);
            }
            auto x=prior;
            Predicted v{};
            evaluate_policy(&p,&b,&x,&v);
            if(v.stop){std::cout<<" 0 0 -1";continue;}
            std::cout<<" "<<v.shoulder-ch<<" "<<v.elbow-ce<<" "<<int(v.retreat!=phase);
        }
        std::cout<<"\n";
    }
}

int main() {
    Cortex chip("checker.text");
    TraceCost costs(chip,"checker.cost");
    std::string label;
    while(std::cin>>label)run(chip,costs,label);
    return 0;
}
