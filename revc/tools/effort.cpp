// Time-domain comparator for the sampled mechanical model. Read one
// configuration at a time on stdin. No physical interfaces.
#include "../plant/effort.hpp"
#include <iostream>
#include <iomanip>
using namespace effort;

struct Trial {
    Setting s;
    double frequency=0.,amplitude=0.,load=0.,pull=0.;
    int steps=0,trace=0;
    std::string name,failure;
    void inputs() {
        need(bool(std::cin>>s.method>>s.bits>>s.J>>s.KT>>s.gear>>s.limit>>s.efficiency
            >>s.R>>s.L>>s.bus>>s.drag>>s.feedback>>s.stiffness>>s.zeta>>s.play
            >>s.fixture>>s.mass>>s.rotor>>s.span>>s.sensitivity>>s.noise>>s.bias
            >>s.kp>>s.ki>>s.filter>>s.damp>>s.cutoff>>s.leak
            >>s.moment_gain>>s.motor_gain>>s.resolution>>s.reaction
            >>s.guard>>s.window>>s.authority_eta>>s.flat>>s.relative>>s.inertia_error>>s.extra
            >>frequency>>amplitude>>load>>pull>>steps>>failure>>trace),"trial input");
        s.check();
        need(steps>=2 && steps<=128 && frequency>=5. && frequency<=500.
             && std::abs(std::round(frequency/5.)-frequency/5.)<1.e-9 && amplitude>0.
             && std::abs(load)+amplitude<=s.cap() && std::abs(pull)<=s.cap(),"trial range");
    }
    double reference(double t) const {
        // Slew static preload in first 40 ms. The tone starts at 100 ms.
        double w=std::clamp((t-.005)/.035,0.,1.);
        return load*w*w*(3.-2.*w)+(t>=.1-1.e-13 ? amplitude*std::sin(tau*frequency*t) : 0.);
    }
};

struct Tone {
    double sum=0.,sinpart=0.,cospart=0.,square=0.,peak=0.;
    int n=0;
    void add(double x,double a,double b) {
        sum+=x;
        sinpart+=x*a;
        cospart+=x*b;
        square+=x*x;
        peak=std::max(peak,std::abs(x));
        ++n;
    }
    void report() const {
        std::cout<<" "<<sum/n<<" "<<2.*sinpart/n<<" "<<2.*cospart/n<<" "<<square/n<<" "<<peak;
    }
};

void run(const Trial& t) {
    Stand y;
    Drive c;
    Capture sensor;
    auto& s=t.s;
    y.setup(s);c.setup(s);
    double dt=h/t.steps;
    const double current_alpha=-std::expm1(-tau*s.feedback*dt);
    const double r_alpha=-std::expm1(-s.R*dt/s.L);
    const double voltage=s.bus*.84/std::sqrt(3.);
    const double gear=s.nominal();
    double actual=0.,age_max=0.,age_min=1.,last_sensor=0.,last_motor=0.;
    double peak=0.,max_error=0.,max_i=0.,max_q=0.,peak_drive=0.,work=0.,peak_link=0.;
    double frozen=0.,frozen_motor=0.;
    int vl=0,exceeded=0,first_clip=-1,stale=0,clip_late=0;
    Tone delivered,transmitted,driving,request,measured;
    torque_guard::Monitor monitor;
    double max_envelope=0.;
    int first_motion=-1,first_observer=-1,updates=0;
    double pitch=s.bits ? tau/(std::ldexp(1.,s.bits)*s.gear) : 0.;
    std::array<double,6> angles{};
    for(int k=0;k<8000;k++) {
        double time=h*k;
        double target=t.reference(time);
        double pos=s.position(y.body.rotor.q);
        double angle=angles[k%6];angles[k%6]=pos;
        if(k==3000) {frozen=sensor.torque;frozen_motor=sensor.estimated;}
        if(k>=3000) {
            if(t.failure=="break" && k==3000) {
                y.fracture=y.body.link.energy(y.body.rotor,y.body.output);
                y.body.link.broken=true;
            }
            if(t.failure=="disconnect")sensor.drop=true;
        }
        // Failures apply to the sampled reading, independent of true force.
        last_sensor=((t.failure=="stuck" || t.failure=="both_stuck") && k>=3000) ? frozen:sensor.torque;
        last_motor=(t.failure=="both_stuck" && k>=3000) ? frozen_motor:sensor.estimated;
        if(t.failure=="invert" && k>=3000)last_sensor=-last_sensor;
        if(t.failure=="gain" && k>=3000)last_sensor*=.5;
        if(t.failure=="joint_gain" && k>=3000) {last_sensor*=.5;last_motor*=.5;}
        bool late=k>=20 && (!sensor.ready || time-sensor.last>.00020834);
        if(late)++stale;
        double age=time-sensor.at;
        if(k>=20 && k%10==0 && !late) {
            age_max=std::max(age_max,age);age_min=std::min(age_min,age);
        }
        if(sensor.ready!=updates && !s.reaction) {
            monitor.append({sensor.angle,last_sensor,last_motor},unsigned(s.window),
                .1*s.J,s.authority_eta,pitch,s.flat,s.relative,s.inertia_error,s.extra);
            updates=sensor.ready;
            if(monitor.flag && first_observer<0)first_observer=k;
        }
        // Diagnostic only unless the selected variant actually uses it.
        double load_angle=std::round(y.body.output.q*65536./tau)*tau/65536.;
        if(first_motion<0 && std::abs(pos-load_angle)*s.gear>364.*tau/65536.)
            first_motion=k;
        bool stop=late || sensor.channel.overload || ((s.guard&2) && monitor.flag) ||
                  ((s.guard&4) && first_motion>=0);
        double u=c.clock(k,target,pos,angle,last_sensor,last_motor,stop,age);
        if(k>=4000 && u!=c.raw && c.trip<0)++clip_late;
        if(c.limited && first_clip<0) first_clip=k;
        double level=0.,middle=0.,inner=0.,start_i=actual;
        if(c.trip>=0)u=0.;
        else if(k>=2) {
            // Compare the command to the separately reconstructed target
            // at the actuation time. No trim is allowed to reverse its sign.
            double reference=t.reference(((k-2)/10)*10*h);
            double aligned=reference<0. ? -u:u;
            max_envelope=std::max({max_envelope,aligned-std::abs(reference)/s.authority_eta,
                                  std::abs(reference)*s.authority_eta-aligned});
        }
        for(int j=0;j<t.steps;j++) {
            double prior=actual;
            const double rate_target=u/gear;
            double emf=y.body.rotor.w*gear/1.5;
            double wanted=s.R*prior+emf+s.L*tau*s.feedback*(rate_target-prior);
            if(std::abs(wanted)>voltage) {
                // Available fundamental phase voltage. No switching detail.
                double source=std::clamp(wanted,-voltage,voltage);
                actual+=r_alpha*((source-emf)/s.R-actual);++vl;
            } else actual+=current_alpha*(rate_target-actual);
            double mean=(prior+actual)*.5;
            double motor=gear*mean;
            double external=(k>=3000 && k<3400) ? t.pull:0.;
            double before=y.reaction(),b=y.link();
            y.step(motor,external,dt);
            double reaction=.5*(before+y.reaction());
            double gear_load=.5*(b+y.link());
            double reading=s.reaction ? reaction : gear_load;
            double sample=s.resolution>0. ? std::round(mean/s.resolution)*s.resolution:mean;
            sensor.advance(time+(j+1)*dt,reading,sample*gear,s.position(y.body.rotor.q),s);
            peak=std::max(peak,std::abs(y.reaction()));
            peak_link=std::max(peak_link,std::abs(y.link()));
            if(std::abs(y.link())>s.span)++exceeded;
            max_i=std::max(max_i,std::abs(actual));
            max_q=std::max(max_q,std::abs(y.body.rotor.q-y.body.output.q));
            max_error=std::max(max_error,std::abs(y.mech_error));
            work+=s.R*mean*mean*dt*1.5;
            level+=reaction/t.steps;middle+=gear_load/t.steps;inner+=motor/t.steps;
        }
        peak_drive=std::max(peak_drive,std::abs(u));
        if(k>=4000) {
            double f=tau*t.frequency*(time+.5*h);
            double a=std::sin(f),b=std::cos(f);
            delivered.add(level,a,b);transmitted.add(middle,a,b);
            driving.add(inner,a,b);
            request.add(u,a,b);
            measured.add(last_sensor,a,b);
        }
        if(t.trace && k%t.trace==0)
            std::cout<<"trace "<<t.name<<" "<<k<<" "<<target<<" "<<u<<" "<<start_i
                     <<" "<<level<<" "<<middle<<" "<<last_sensor<<" "<<last_motor<<" "<<c.damping
                     <<" "<<pos<<" "<<y.body.output.q<<" "<<age<<" "<<c.trip<<"\n";
    }
    need(std::isfinite(peak) && std::isfinite(y.mech_error) &&
         std::isfinite(delivered.square) && delivered.n==4000 &&
         sensor.count==368640 && sensor.ready>0,"unfinished effort run");
    std::cout<<"row "<<t.name<<" "<<peak<<" "<<peak_link<<" "<<max_i<<" "<<max_q
             <<" "<<c.largest<<" "<<c.highest<<" "<<c.limited<<" "<<first_clip<<" "<<clip_late
             <<" "<<vl<<" "<<exceeded<<" "<<stale<<" "<<c.trip<<" "<<age_min<<" "<<age_max
             <<" "<<max_error<<" "<<y.body.drive<<" "<<work<<" "<<peak_drive<<" "<<sensor.ready
             <<" "<<first_motion<<" "<<first_observer<<" "<<monitor.worst<<" "<<monitor.peak
             <<" "<<monitor.spread<<" "<<c.trimmed<<" "<<max_envelope;
    delivered.report();transmitted.report();driving.report();request.report();measured.report();
    std::cout<<"\n";
}

int main(){
    std::cout<<std::setprecision(12);
    Trial test;
    while(std::cin>>test.name) {test.inputs();run(test);}
}
