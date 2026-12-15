// The executed controller sees the same ADC and encoder models as the
// original moving fixture. Only the motor plant gets a reduced voltage
// trace. None of the effective edges below is a physical gate command.
#define M4_EXTERNAL_LOAD
#include "live.cpp"
#include <map>
#include <array>

struct Point {
    double current, up_ns, down_ns, lo, hi, joule;
};

struct Curves {
    std::vector<Point> points;
    void read(unsigned length) {
        require(length>4 && length<4000,"number of grid points");
        for(unsigned j=0;j<length;j++) {
            Point p;
            if(!(std::cin>>p.current>>p.up_ns>>p.down_ns>>p.lo>>p.hi>>p.joule))
                throw std::logic_error("curve data");
            require(p.up_ns>0 && p.down_ns>0 && p.up_ns<200 && p.down_ns<200 &&
                    p.lo>=0 && p.hi>=0 && p.joule>0 && p.joule<.01,"curve range");
            require(!j || p.current>points.back().current,"curve order");
            points.push_back(p);
        }
    }
    Point at(double i) const {
        require(!points.empty() && i>=points.front().current && i<=points.back().current,
                "outside switching data");
        auto p=std::lower_bound(points.begin()+1,points.end(),i,
                              [](const auto& z,double x){return z.current<x;});
        auto& lo=*(p-1);
        auto& hi=*p;
        double f=(i-lo.current)/(hi.current-lo.current);
        auto mix=[&](double x,double y){return x+f*(y-x);};
        return {i,mix(lo.up_ns,hi.up_ns),mix(lo.down_ns,hi.down_ns),
                mix(lo.lo,hi.lo),mix(lo.hi,hi.hi),mix(lo.joule,hi.joule)};
    }
};

struct Action {
    double changes=0., loss_J=0., switch_J=0., spread_J=0., i2s=0.;
    double worst_A=0., sum_active_s=0.;
    unsigned openings=0,closings=0;
    double at[3]{},first[3]{},arrival[3]{},time[3]{};
    bool pending[3]{};
    void interval(const Circuit& rig,int k,double end,const Curves& table) {
        double a=first[k],b=rig.motor.i[k],span=end-at[k];
        require(span>=-1.e-15,"reversed integration");
        if(span<=0.)return;
        bool high=rig.gate&(8u<<k);
        auto watts=[&](double i) {
            auto pt=table.at(i);
            return high?pt.hi:pt.lo;
        };
        // Piecewise-linear ripple between actual turn times. Compare
        // with the plant's direct integral of current squared.
        loss_J+=span*(watts(a)+4.*watts(.5*(a+b))+watts(b))/6.;
        i2s+=span*(a*a+a*b+b*b)/3.;
        at[k]=end;
        first[k]=b;
        sum_active_s+=span;
    }
    static int leg(unsigned word) {
        for(int k=0;k<3;k++)if(word==(1u<<k) || word==(8u<<k))return k;
        throw std::logic_error("gate identity");
    }
    void pulse(const Circuit& rig,const Circuit::Event& e,const Curves& table,
               std::vector<Circuit::Event>& trace,unsigned here,bool refine) {
        int k=leg(e.word);
        bool up=e.word<8u;
        require(!pending[k] && (rig.gate&e.word),"invalid outgoing arm");
        double i=rig.motor.i[k];
        auto p=table.at(i);
        double delay=(up?p.up_ns:p.down_ns)*1.e-9;
        if(refine) {
            // Test sensitivity to the current change during a transition.
            // Use only the slope immediately before the opening command.
            double deriv=(rig.motor.winding_v[k]-rig.motor.emf[k]-rig.motor.p.R*i)/rig.motor.p.L;
            p=table.at(i+.5*delay*deriv);
            delay=(up?p.up_ns:p.down_ns)*1.e-9;
        }
        require(e.t+delay<frame_s && delay>0,"handoff outside frame");
        unsigned target=up?(8u<<k):(1u<<k);
        Circuit::Event next{e.t+delay,Circuit::CLOSE,target};
        auto nextEvent=std::upper_bound(trace.begin()+here,trace.end(),next);
        trace.insert(nextEvent,next);
        changes+=(up?-1.:1.)*delay*rig.voltage;
        pending[k]=true;
        time[k]=e.t+delay;
        arrival[k]=i;
        // The map stores the two edges at a single frozen current.
        // Allocate half of each local pair to that edge, and retain
        // sensitivity to allocating all the energy at either edge.
        switch_J+=.5*p.joule;
        spread_J+=(up?1.:-1.)*p.joule;
        ++openings;
    }
    void apply(Circuit& rig,const Circuit::Event& e,const Curves& table) {
        int k=leg(e.word);
        require(pending[k] && e.t==time[k] && !(rig.gate&e.word),"invalid voltage edge");
        interval(rig,k,e.t,table);
        worst_A=std::max(worst_A,std::abs(rig.motor.i[k]-arrival[k]));
        pending[k]=false;
        rig.gate=(rig.gate&~(9u<<k))|e.word;
        require(!(rig.gate&(rig.gate>>3)),"invalid terminal assignment");
        ++closings;
    }
};

using AngleCapture=unsigned (*)(const Circuit&);
void run_reduced(Circuit& rig,Cortex& cpu,const Curves& table,bool refine,AngleCapture capture=nullptr) {
    rig.initialize(cpu);
    if(rig.coupling) {rig.coupling->prepared(rig);cpu.setup(rig.ctrl.cfg);}
    require(rig.voltage==48. && rig.motor.p.L>15.e-6 && rig.motor.p.L<17.e-6,"plant identification");
    // An equal-area step already includes the preceding dead interval,
    // capacitive slew and reverse conduction. Do not add them twice.
    rig.motor.p.pole_C=0.;
    const double dt=frame_s/(1800.*rig.oversample);
    auto& c=rig.ctrl;
    for(int j=0;j<rig.frames;j++) {
        Circuit::Stats stats;
        Action clk;
        rig.active=c.bad<0 && !c.analog;
        rig.broken=j>=rig.origin;
        if(rig.coupling)rig.coupling->begin(rig,j);
        if(!rig.active)rig.gate=0;
        else require(rig.gate==56,"missing high terminal");
        auto events=rig.schedule();
        auto endings=std::remove_if(events.begin(),events.end(),[](auto e){return e.type==Circuit::CLOSE;});
        require(unsigned(events.end()-endings)==(rig.active?6*rig.carrier:0),"paired commands");
        events.erase(endings,events.end());
        for(int k=0;k<3;k++)clk.first[k]=rig.motor.i[k];
        double start=0.;
        unsigned edge=0;
        double energy0=rig.motor.e.winding;
        for(int sub=1;sub<=1800*rig.oversample;sub++) {
            double finish=sub*dt;
            while(edge<events.size() && events[edge].t<=finish+1.e-16) {
                auto e=events[edge++];
                rig.evolve(e.t-start,start,j,stats);
                start=e.t;
                if(e.type==Circuit::OPEN) {
                    if(!c.analog)clk.pulse(rig,e,table,events,edge,refine);
                } else if(e.type==Circuit::CLOSE) {
                    if(!c.analog)clk.apply(rig,e,table);
                } else if(e.type==Circuit::POSITION) {
                    int count=std::lround(rig.motor.theta()*4096./tau);
                    if(!(rig.broken && rig.test=="freeze"))
                        c.oriented=capture?capture(rig):((unsigned(count)*7u*16u)&65535u);
                } else if(e.type==Circuit::READ)rig.measure(e.word,j,cpu,stats);
            }
            rig.evolve(finish-start,start,j,stats);
            start=finish;
        }
        require(edge==events.size() && stats.conversions==c.cfg.n,"missing event");
        bool live=rig.active && !c.analog;
        if(live) {
            require(clk.openings==6*rig.carrier && clk.closings==clk.openings,"handoffs");
            for(int k=0;k<3;k++)clk.interval(rig,k,frame_s,table);
            require(std::abs(3.*frame_s-clk.sum_active_s)<1.e-14 && rig.gate==56,"phase coverage");
        }
        for(int k=0;k<3;k++)c.pending[k]=c.next.pulse[k];
        if(rig.coupling && rig.coupling->report(rig,j,stats.q,stats.peak))continue;
        std::cout<<rig.name<<" "<<j<<" "<<stats.q<<" "<<stats.d<<" "<<stats.q2
                 <<" "<<stats.dc<<" "<<stats.peak<<" "<<c.next.q<<" "<<c.next.d
                 <<" "<<c.instructions<<" "<<c.next.stop<<" "<<c.analog
                 <<" "<<rig.active<<" "<<c.in.request_uA<<" "<<c.pending[0]
                 <<" "<<c.pending[1]<<" "<<c.pending[2]
                 <<" "<<live<<" "<<clk.openings<<" "<<clk.closings<<" "<<clk.changes/frame_s
                 <<" "<<clk.loss_J/frame_s<<" "<<clk.switch_J/frame_s
                 <<" "<<clk.spread_J/frame_s<<" "<<clk.worst_A
                 <<" "<<clk.i2s/frame_s<<" "<<(rig.motor.e.winding-energy0)/(frame_s*rig.motor.p.R)
                 <<"\n";
    }
}

#ifndef AREA_EXTERNAL_LOAD
int main() {
    Cortex cpu("function.text");
    std::cout<<std::setprecision(12);
    unsigned n;
    if(!(std::cin>>n))return 1;
    std::map<std::string,Curves> tables;
    for(unsigned k=0;k<n;k++) {
        std::string label;
        unsigned q;
        if(!(std::cin>>label>>q))return 2;
        tables[label].read(q);
    }
    std::string code,name;
    unsigned refine;
    while(std::cin>>code>>refine>>name) {
        Circuit rig;rig.name=name;
        if(code=="base")rig.run(cpu);
        else run_reduced(rig,cpu,tables.at(code),refine);
    }
}
#endif
