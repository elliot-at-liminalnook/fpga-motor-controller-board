#pragma once
#include "object.hpp"

namespace touch {
#define FIELD(name, default_value) double name;
struct Tactile {
#include "tactile.def"
};
struct Routine {
#include "routine.def"
};
#undef FIELD

struct Touch {
    double shear=0.,press=0.,local=0.;
    void add(double force,double small,double tangential) {
        shear+=force;
        press+=small;
        local+=tangential;
    }
    void filter(const Touch& a,double gain) {
        shear+=(a.shear-shear)*gain;
        press+=(a.press-press)*gain;
        local+=(a.local-local)*gain;
    }
};

struct Packet {
    int tick=0;
    Touch a,b;
    double hand=0.,travel=0.;
    bool optic=false;
    double normal=0.;
};

#include "support.hpp"

// The simulated instruments are the only connection from the object's
// motion or shear to the pickup law. Integrate each pressure interval,
// quantize the latest optical displacement, then delay both signals.
class Instruments {
    const Tactile& s;
    Noise force,optic;
    std::array<Packet,129> queue{};
    Touch a,b,l,r;
    double delta=0.,pressure=0.;

    double present=1.,previous=0.,za=0.,zb=0.;
    Touch transducer(const Touch& x,double& old,double bias) {
        double n=x.press/s.sample, y=x.local/s.sample, t=x.shear/s.sample;
        double w=force.unit();
        double u=present*w+previous*old;
        old=w;
        return {t*s.total_scale+u*s.whole_std+bias,
                n*s.normal_scale+s.preload+force.unit()*s.zone_std,
                y*s.shear_scale+s.zero+s.normal_leak*n+s.patch_leak*t+force.unit()*s.zone_std};
    }
public:
    explicit Instruments(const Tactile& s) : s(s),force(s.seed,53243),optic(s.seed,9649) {
        require(abs(s.whole_corr)<=.5,"adjacent shear readings");
        if(s.whole_corr) {
            present=std::sqrt(.5+.5*std::sqrt(1.-4.*sq(s.whole_corr)));
            previous=s.whole_corr/present;
            za=force.unit();
            zb=force.unit();
        }
        require(whole(s.sample,1,512) && whole(s.wait,0,128) && whole(s.flow,1,100)
                && whole(s.seed,1,2147483647) && s.whole_std>=0. && s.zone_std>=0.
                && s.sigma>=0. && s.pitch>=0. && s.cut>=0. && s.seized>=0.
                && s.blind>=0. && whole(s.combined,0,1), "tactile instrument settings");
    }
    Packet observe(int tick,const Capture& p,double left,double right) {
        pressure+=.5*(left+right);
        a.add(p.shear_a,s.combined ? p.ona : p.normal_a,s.combined ? p.shear_a : p.strip_a);
        b.add(p.shear_b,s.combined ? p.onb : p.normal_b,s.combined ? p.shear_b : p.strip_b);
        if(tick%int(s.sample)) return {};
        const int index=tick/int(s.sample);
        if(tick*dt<s.seized) {
            bool shifted=tick*dt>=s.whole_change;
            l=transducer(a,za,s.whole_a+(shifted ? s.whole_da : 0.));
            r=transducer(b,zb,s.whole_b+(shifted ? s.whole_db : 0.));
        }
        a=b={};
        bool read=index%int(s.flow)==0;
        if(read && tick*dt<s.blind) {
            delta=p.relative*s.scale+optic.unit()*s.sigma+s.rate*tick*dt;
            if(s.pitch) delta=std::round(delta/s.pitch)*s.pitch;
        }
        queue[index%129]=(tick*dt<s.cut) ? Packet{tick,l,r,p.lift,delta,read,pressure/s.sample} : Packet{};
        pressure=0.;
        return queue[(index+129-int(s.wait))%129];
    }
};

// One-finger load estimate. The controller sees total shear and the
// normal and tangential readings on the small patch. Nothing here
// specifies its load share, coefficient, shape or deformation.
struct Support {
    Touch sensor;
    double bound=0.;
    double requested(const Routine& c,double additional,bool& missing) {
        if(c.style==0.) return 0.;
        const double force=max(0.,sensor.shear);
        double friction=c.prior;
        if(c.style==2.) {
            if(sensor.press<c.min_zone) {
                missing=true;
                friction=c.fallback;
            } else {
                double ratio=(sensor.local-c.offset)/(sensor.press+c.offset);
                bound=max(bound,ratio);
                friction=max(c.fallback,bound);
            }
        } else bound=friction;
        return c.reserve*(force+additional)/friction;
    }
};

class Pickup {
    const Routine& c;
    Support left,right;
    TestLift test;
    Rescue catch_load;
    double grip=0.,stationary=0.,prior_a=0.,prior_b=0.;
    bool frozen=false;
    Packet arrived{};
    int count=0,used=0;
    struct Snapshot { double t=0.,load=0.; };
    std::array<Snapshot,2048> history{};
    double wanted=0.,goal=0.,confirmed=0.,observed=0.,lift=0.,velocity=0.;
    double epoch=0.,base=0.,rate=0.,retreat=0.;
    bool lower=false;
    int stage=0;
    bool missing=false,limit=false,lost=false;

    static double integral(double u) { return u*u*u*(1.-.5*u); }
    static double smooth(double u) { return u*u*(3.-2.*u); }
    static double fifth(double u) { return u*u*u*(10.+u*(-15.+6.*u)); }

    double dip(double t) const {
        if(!lower) return 0.;
        double s=t-catch_load.begin-c.yield_delay;
        if(s<=0.) return 0.;
        double v=c.yield_speed,a=c.yield_accel,b=c.yield_brake;
        if(s<=a) return v*a*integral(s/a);
        double u=(s-a)/b;
        if(u<1.) return v*(.5*a+b*(u-integral(u)));
        return v*.5*(a+b)*(1.-fifth(min(1.,(s-a-b)/c.recover)));
    }

    void advance(int state,double now) {
        epoch=now;
        base=lift;
        rate=velocity;
        stage=state;
    }

    void update(double now,double pressure) {
        const auto& m=arrived;
        if(!m.tick || m.tick==used) return;
        int step=m.tick-used;
        used=m.tick;
        const double gain=1.-std::exp(-tau*c.band*dt*step);
        left.sensor.filter(m.a,gain);
        right.sensor.filter(m.b,gain);
        grip+=(m.normal-grip)*gain;
        if(c.freeze) {
            bool same=m.a.shear==prior_a && m.b.shear==prior_b;
            stationary=same ? stationary+step*dt : 0.;
            prior_a=m.a.shear;
            prior_b=m.b.shear;
            if(stationary>=c.freeze) frozen=true;
        }
        double load=left.sensor.shear+right.sensor.shear;
        double start=m.tick*dt-c.slack;
        int i=count-1;
        while(i>=0 && count-i<2048 && history[i%2048].t>start+1.e-12) --i;
        double change=0.,look=0.;
        bool ready=(i>=0 && count-i<2048);
        if(ready) {
            const auto& old=history[i%2048];
            change=load-old.load;
            look=.5*c.predict*max(0.,change)/(m.tick*dt-old.t);
        }
        history[count++%2048]={m.tick*dt,load};
        if(m.optic) observed=m.hand-m.travel;
        if(frozen || stage<1 || m.tick*dt<c.start) return;

        if(load>=c.lowest) {
            double a=left.requested(c,look,missing);
            double b=right.requested(c,look,missing);
            wanted=max(wanted,max(a,b));
        }
        if(stage==1 && now>=c.start+c.ease) {
            bool approved=!c.test || (ready && test.evaluate(c,m.tick*dt,m.hand,grip,
                              load,change,look,wanted));
            bool detected=(c.arm==1. ? (m.optic && observed>=c.distance) :
                           c.arm==2. ? (ready && change<=c.mindelta) :
                           c.arm==3. ? lift>=c.timed : approved);
            if(approved && detected && load>=c.lowest) {
                confirmed=now;
                stage=2;
            }
        }
        catch_load.update(c,stage,m,dt*step,load,grip,epoch,base,rate,wanted);
        if(catch_load.triggers && !catch_load.begin) {
            catch_load.begin=now;
            lower=stage==4 && c.yield_speed && (catch_load.code&1);
        }
        if(wanted>c.limit) limit=true;
        goal=max(pressure,min(wanted,c.limit));
    }

public:
    explicit Pickup(const Routine& c) : c(c) {
        require(c.slope_check>=0. && c.slope_check<=1. && c.confidence>=0.
              && c.lock_time>=0. && c.impulse>=0. && c.tolerance>=0. && c.tolerance<1.
              && c.catch_tau>=0. && c.cap_rate>=0. && c.sprint>=0. && c.sprint<=1. && c.sprint_time>0. && c.sprint_time<=.2,
                "trial motion budget");
        require(whole(c.test,0,1) && c.test_step>0. && c.test_wait>0. && c.flat>=0.
                && c.noise>=0. && c.verify>0. && c.verify<1. && c.freeze>=0.
                && whole(c.rescue,0,3) && c.deficit>0. && c.deficit<1.
                && c.min_time>=0. && c.motion>0. && c.catch_step>=1. && c.catch_limit>=1.
                && c.catch_rise>0. && c.catch_gain>=1. && c.repeat>0.
                && c.refit>=0. && c.refit<c.repeat && c.learn>=0. && c.yield_speed>=0.
                && c.yield_delay>=0. && c.yield_accel>0. && c.yield_brake>0. && c.recover>0.
                && .5*c.yield_speed*(c.yield_accel+c.yield_brake)<=.2*c.up,
               "support test settings");
        require(whole(c.arm,0,4) && (c.arm!=4. || c.test) && whole(c.style,0,2)
               && c.start>c.shutdown && c.up>c.stroke && c.stroke>0.
               && c.explore>0. && c.ease>0. && c.distance>0. && c.continuation>0.
               && c.timed>=0. && c.limit>0. && c.rise>0. && c.prior>0.
               && c.fallback>0. && c.min_zone>0. && c.reserve>0.
               && c.offset>=0. && c.band>0. && c.settle>=0.
               && c.slack>=dt && c.slack<.1 && c.lowest>0. && c.predict>=0.
               && c.shutdown>0.,"pickup settings");
    }
    void receive(const Packet& p) { if(p.tick) arrived=p; }

    void frame(int j,Frame& l,Frame& r,Motion& path) {
        if(!c.arm) return;
        double now=j*dt;
        require(l.target==r.target && l.target>=0. && l.target<=c.limit && path.lift==0.,
                "pickup needs mirrored pressure within allowance and control of lift");
        if(!stage && now>=c.start) {
            stage=1;
            goal=wanted=l.target;
        }
        update(now,l.target);
        if(stage>0 && (frozen || (j-used)*dt>c.shutdown)) {
            lost=true;
            advance(-1,now);
        }
        if(stage==1 && c.test && c.confidence && !test.resolved &&
           arrived.hand>=6.*c.slack*c.explore) advance(-1,now);
        if(stage==2 && now>=confirmed+c.settle) advance(3,now);
        if((stage==1 || stage==2) && lift>=c.stroke) advance(-1,now);

        if(stage!=0) {
            // Never ask for a squeeze beyond the explicit task ceiling.
            // This law is specific to loading. It makes no claim about
            // reducing force safely in flight or after data loss.
            if(stage>0) {
                bool recent=catch_load.triggers && now<catch_load.begin+c.sprint_time;
                double slew=recent ? c.catch_rise : c.rise;
                double shape=recent ? c.catch_tau+c.cap_rate*clamp((goal-5.)/2.,0.,1.) : 0.;
                double x=max(pressure,l.target);
                if(shape) slew=min(slew,max(0.,(goal-x)/shape));
                pressure=min(goal,x+dt*slew);
            }
            double f=l.target>0. ? max(l.target,pressure) : 0.;
            l.target=r.target=f;
        }

        double t=(j+1)*dt;
        if(stage==1 || stage==2) {
            double elapsed=t-c.start;
            double z=min(1.,elapsed/c.ease);
            velocity=c.explore*smooth(z);
            lift=c.explore*(c.ease*integral(z)+max(0.,elapsed-c.ease));
        } else if(stage==3) {
            double u=min(1.,(t-epoch)/c.continuation);
            lift=base+(c.up-base)*fifth(u)+rate*c.continuation*u*
                       (1.+sq(u)*(-6.+u*(8.-3.*u)));
            velocity=(c.up-base)*30.*sq(u*(1.-u))/c.continuation+
                     rate*(1.+sq(u)*(-18.+u*(32.-15.*u)));
            if(u>=1.) stage=4;
        } else if(stage==-1) {
            // Bounded deceleration for missing readings or exhausted
            // exploration. No automatic restart.
            double z=min(1.,(t-epoch)/c.ease);
            lift=base+rate*c.ease*(z-integral(z));
            velocity=rate*(1.-smooth(z));
        }
        // Optional excursion only from an already stationary target. The
        // trajectory presumes a separately approved free corridor. A
        // fault freezes this addition, including any unfinished return.
        if(stage>=0) retreat=dip(t);
        path.lift=lift-retreat;
    }
    double allowance(int tick) const {
        return (stage>=2 && catch_load.triggers && tick*dt<catch_load.begin+c.sprint_time)
            ? c.sprint : 0.;
    }
    void report(Capture& p) const {
        p.stage=stage; p.taken=used*dt; p.fresh=count;
        p.indicated=observed;
        p.read_shear_a=left.sensor.shear; p.read_shear_b=right.sensor.shear;
        p.read_zone_a=left.sensor.local; p.read_zone_b=right.sensor.local;
        p.read_normal_a=left.sensor.press; p.read_normal_b=right.sensor.press;
        p.bound_a=left.bound; p.bound_b=right.bound;
        p.wanted=wanted; p.clipped=limit; p.missing=missing; p.lost=lost;
        p.total_press=grip; p.trial_count=test.count; p.checking=test.active;
        p.duplicate=frozen; p.weighed=catch_load.reference; p.anticipated=catch_load.expected;
        p.observable=test.resolved;
        p.shortfall=catch_load.shortfall;
        p.yield_m=retreat; p.catch_on=catch_load.begin;
        p.alarm=catch_load.code; p.corrections=catch_load.triggers; p.rejected=catch_load.rejected;
    }
private:
    double pressure=0.;
};
} // namespace touch
