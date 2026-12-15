// Two simultaneous current controllers on a coupled limb. The high-level
// position law runs in the host process. Only the current calculations
// use the two emulated Cortex-M4 engines. No boot or programming image.
#define M4_EXTERNAL_LOAD
#include "live.cpp"
#include "trace_cost.hpp"
#include "../plant/serial_arm.hpp"

using limb::Pair;
using limb::Geometry;

struct Axis: Coupling {
    Circuit c;
    Cortex& cpu;
    TraceCost& meter;
    servo::Controller servo{};
    servo::Target aim{};
    unsigned standard=0,busy=0;
    int maximum=0;
    double request=0.,unlimited=0.;
    bool saturated=false;
    Measurements memory[2]{};
    explicit Axis(Cortex& core,TraceCost& cost):cpu(core),meter(cost) {
        c.coupling=this;
    }
    bool imposed() const override{return false;}
    void prepared(Circuit&) override{}
    void begin(Circuit&,int) override{}
    void motion(Circuit&,double) override{}
    void pulse(unsigned,int) override{}
    void sample(Circuit& rig,unsigned) override {
        auto& in=rig.ctrl.in;
        in.request_uA=std::lround(request*1.e6);
        auto& previous=memory[in.sequence%2];
        auto current=in;
        if(rig.broken && rig.test=="lag") {
            // Delay all five current conversion windows by two frames while
            // continuing to indicate fresh data. Leave angle undelayed.
            std::memcpy(in.raw,previous.raw,sizeof(in.raw));
        }
        previous=current;
        if(rig.broken && rig.test=="backward") {
            in.angle=(0u-in.angle)&65535u;
            if(rig.ctrl.feed==2)in.timed_span=-in.timed_span;
        }
        if(rig.broken && rig.test=="writer")in.request_uA=-in.request_uA;
    }
    bool report(Circuit&,int,double,double) override{return false;}
    void initialize(double limit) {
        require(bool(std::cin>>c.name),"missing drive");
        c.initialize(cpu);
        require(c.motor.joint.q==0. && c.carrier==3 && c.ctrl.cfg.half==1400 &&
                c.limit>=limit && limit>0.,"rig geometry");
        auto& s=servo.gains;
        s.limit=limit;
        s.kt=c.motor.p.gear*c.motor.p.Kt;
        s.efficiency=c.motor.p.efficiency;
    }
    void prepare(int frame,int fault) {
        c.active=c.ctrl.bad<0 && !c.ctrl.analog;
        c.broken=frame>=fault;
        if(!c.active)c.gate=0;
        else require(c.gate==56,"not high at frame start");
    }
    void event(Circuit::Event e,int frame,Circuit::Stats& data) {
        if(e.type==Circuit::OPEN)c.gate&=~e.word;
        else if(e.type==Circuit::CLOSE && !c.ctrl.analog)c.gate|=e.word;
        else if(e.type==Circuit::POSITION) {
            int counts=std::lround(c.motor.theta()*4096./tau);
            if(!(c.broken && c.test=="freeze"))
                c.ctrl.oriented=(unsigned(counts)*7u*16u)&65535u;
        } else if(e.type==Circuit::READ)c.measure(e.word,frame,cpu,data);
    }
    void finish(const Circuit::Stats& data) {
        auto& k=c.ctrl;
        require(data.conversions==k.cfg.n,"skipped conversion");
        auto cost=meter.finish(k.instructions);
        standard=cost.nominal;busy=cost.busy;
        k.bank=k.next.sequence;
        for(int j=0;j<3;++j) {
            unsigned a=k.bank.width[0][j],b=k.bank.width[1][j],d=k.bank.width[2][j];
            if(k.next.stop)require(!(a|b|d) && !k.hist.carry.mode && !k.hist.carry.remainder[j],"stop state");
            else require(a==d && a+1>=b && b+1>=a && a>=112 && b>=112 && a<=1288 && b<=1288 &&
                         (k.cfg.format==3 || a==b),"active counts");
        }
    }
    void position(double mass,double load,servo::Target ref,double width) {
        auto& g=servo.gains;
        g.J=mass;
        aim=ref;
        aim.load=load;
        uint16_t count=uint16_t(std::lround(c.motor.joint.q/servo::quantum));
        friction::update(servo,count,aim,width,g.efficiency);
    }
    double correction() const {
        return (servo.request-aim.load)/servo.gains.J-aim.a;
    }
    void set(double width,double coupled,double ramp) {
        auto& g=servo.gains;
        double effort=servo.request+coupled;
        double move=(aim.q-servo.q+aim.w/(tau*g.bandwidth))/width;
        unlimited=effort*friction::scale(effort,move,g.efficiency)/g.kt*ramp;
        request=std::clamp(unlimited,-g.limit,g.limit);
        saturated=request!=unlimited;
    }
    double electric() const {
        auto& m=c.motor;
        return m.e.dc-m.e.electric_losses()-m.e.shaft-m.e.floating-m.field();
    }
    void emit(const Circuit::Stats& data,servo::Target end) const {
        auto& m=c.motor;
        auto& k=c.ctrl;
        std::cout<<" "<<end.q<<" "<<end.w<<" "<<m.joint.q<<" "<<m.joint.w
                 <<" "<<unlimited<<" "<<k.in.request_uA<<" "<<data.q<<" "<<data.d<<" "<<k.next.q
                 <<" "<<data.peak<<" "<<data.dc<<" "<<m.e.dc<<" "<<m.e.electric_losses()
                 <<" "<<m.e.shaft<<" "<<electric()<<" "<<c.active<<" "<<k.next.stop<<" "<<k.analog
                 <<" "<<saturated<<" "<<standard<<" "<<busy;
        for(auto& row:k.bank.width)for(auto width:row)std::cout<<" "<<width;
    }
};

struct Run {
    limb::Mechanism arm;
    Geometry estimate;
    Axis h,e;
    int coupled=0,travel=0,frames=0,fault=0;
    double band=0.,limit=0.,barrier=0.,push=0.,sag=1.,bias=0.;
    bool track=false;
    static constexpr int release=240,start=400,pause=500;
    Run(Cortex& left,Cortex& right,TraceCost& one,TraceCost& two):
        h(left,one),e(right,two) {}
    void geometry(Geometry& g) {
        require(bool(std::cin>>g.hh>>g.he>>g.ee>>g.gh>>g.ge>>g.l1>>g.l2),"link inputs");
        g.check();
    }
    void initialize() {
        geometry(arm.body);geometry(estimate);
        require(bool(std::cin>>coupled>>travel>>frames>>fault>>band>>limit>>barrier
                      >>push>>sag>>track>>bias),"trajectory inputs");
        require(coupled>=0 && coupled<=2 && travel>=800 && travel<=3000 && frames>start &&
                frames<=8000 && fault>=start && band>0 && sag>0 && sag<=1.,"timing");
        h.initialize(limit);
        e.initialize(30.);
        require(h.c.oversample==e.c.oversample && h.c.voltage==e.c.voltage,"separate clocks or supplies");
        require(h.c.motor.p.gear==12 && e.c.motor.p.gear==8,"arm reductions");
        arm.contact=barrier;
        arm.damping=barrier>0.?18.:0.;
        arm.barrier=.024;
    }
    servo::Target trajectory(double frame,double amplitude) const {
        auto r=servo::move((frame-start)*frame_s,travel*frame_s,amplitude);
        auto back=servo::move((frame-start-travel-pause)*frame_s,travel*frame_s,-amplitude);
        return {r.q+back.q,r.w+back.w,r.a+back.a,0.};
    }
    void task(int j) {
        auto a=trajectory(j,.080),b=trajectory(j,.040);
        auto m=estimate.mass(std::cos(b.q));
        auto g=estimate.bias({a.w,b.w},std::sin(b.q),std::cos(a.q),std::cos(a.q+b.q));
        // Compare independent axes against cross-acceleration feedforward
        // and the full coupled position correction at the 2 kHz task.
        h.position(m.a,g.h+(coupled ? m.b*b.a:0.),a,band);
        e.position(m.d,g.e+(coupled ? m.b*a.a:0.),b,band);
        double ramp=std::min(1.,j/160.);
        h.set(band,coupled==2?m.b*e.correction():0.,ramp);
        e.set(band,coupled==2?m.b*h.correction():0.,ramp);
    }
    void evolve(double a,double b,int frame,Circuit::Stats& x,Circuit::Stats& y) {
        double dt=b-a;
        if(dt<1.e-15)return;
        h.c.evolve(dt,a,frame,x);
        e.c.evolve(dt,a,frame,y);
        auto& left=h.c.motor;
        auto& right=e.c.motor;
        if(frame>=release) {
            Pair effort{left.shaft_Nm*left.p.gear,right.shaft_Nm*right.p.gear};
            Pair eta{left.p.efficiency,right.p.efficiency};
            double extra=frame>=fault && frame<fault+400 ? push:0.;
            arm.advance(effort,eta,{bias,extra},dt);
            left.joint.w=arm.w.h;right.joint.w=arm.w.e;
        }
    }
    void execute(const std::string& label) {
        initialize();
        for(int j=0;j<frames;j++) {
            if(j%10==0)task(j);
            if(j==fault && sag<1.)for(auto a:{&h,&e}) {
                a->c.voltage*=sag;
                if(track) {
                    a->c.ctrl.cfg.inverse_bus=1./a->c.voltage;
                    a->cpu.setup(a->c.ctrl.cfg);
                }
            }
            h.prepare(j,fault);e.prepare(j,fault);
            auto left=h.c.schedule(),right=e.c.schedule();
            Circuit::Stats x,y;
            double at=0.;
            size_t u=0,v=0;
            int n=1800*h.c.oversample;
            arm.peak_force=arm.peak_penetration=0.;
            for(int k=1;k<=n;k++) {
                const double t=k*(frame_s/n);
                for(;;) {
                    double l=u<left.size()?left[u].t:frame_s*2;
                    double r=v<right.size()?right[v].t:frame_s*2;
                    double b=std::min(l,r);
                    if(b>t+1.e-16)break;
                    evolve(at,b,j,x,y);
                    at=b;
                    if(l==b)h.event(left[u++],j,x);
                    if(r==b)e.event(right[v++],j,y);
                }
                evolve(at,t,j,x,y);
                at=t;
            }
            h.finish(x);e.finish(y);
            require(u==left.size() && v==right.size() &&
                    std::abs(arm.q.h-h.c.motor.joint.q)<1.e-11 &&
                    std::abs(arm.q.e-e.c.motor.joint.q)<1.e-11,"motion frame");
            std::cout<<label<<" "<<j<<" "<<arm.peak_force<<" "<<arm.peak_penetration
                     <<" "<<arm.stored()<<" "<<arm.loss<<" "<<arm.external
                     <<" "<<arm.contact_loss<<" "<<arm.mismatch()<<" "<<h.c.voltage;
            h.emit(x,trajectory(j+1,.08));e.emit(y,trajectory(j+1,.04));
            std::cout<<"\n";
        }
    }
};

int main() {
    Cortex left("function.text"),right("function.text");
    TraceCost one(left,"step.cost"),two(right,"step.cost");
    std::cout<<std::setprecision(12);
    std::string label;
    while(std::cin>>label) {
        Run arm(left,right,one,two);
        arm.execute(label);
    }
}
