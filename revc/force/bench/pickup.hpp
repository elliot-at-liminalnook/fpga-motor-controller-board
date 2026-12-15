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
};

// The simulated instruments are the only connection from the object's
// motion or shear to the pickup law. Integrate each pressure interval,
// quantize the latest optical displacement, then delay both signals.
class Instruments {
    const Tactile& s;
    Noise force,optic;
    std::array<Packet,129> queue{};
    Touch a,b,l,r;
    double delta=0.;

    Touch transducer(const Touch& x) {
        double n=x.press/s.sample, y=x.local/s.sample, t=x.shear/s.sample;
        return {t*s.total_scale+force.unit()*s.whole_std,
                n*s.normal_scale+s.preload+force.unit()*s.zone_std,
                y*s.shear_scale+s.zero+s.normal_leak*n+s.patch_leak*t+force.unit()*s.zone_std};
    }
public:
    explicit Instruments(const Tactile& s) : s(s),force(s.seed,53243),optic(s.seed,9649) {
        require(whole(s.sample,1,512) && whole(s.wait,0,128) && whole(s.flow,1,100)
                && whole(s.seed,1,2147483647) && s.whole_std>=0. && s.zone_std>=0.
                && s.sigma>=0. && s.pitch>=0. && s.cut>=0. && s.seized>=0.
                && s.blind>=0. && whole(s.combined,0,1), "tactile instrument settings");
    }
    Packet observe(int tick,const Capture& p) {
        a.add(p.shear_a,s.combined ? p.ona : p.normal_a,s.combined ? p.shear_a : p.strip_a);
        b.add(p.shear_b,s.combined ? p.onb : p.normal_b,s.combined ? p.shear_b : p.strip_b);
        if(tick%int(s.sample)) return {};
        const int index=tick/int(s.sample);
        if(tick*dt<s.seized) {
            l=transducer(a);
            r=transducer(b);
        }
        a=b={};
        bool read=index%int(s.flow)==0;
        if(read && tick*dt<s.blind) {
            delta=p.relative*s.scale+optic.unit()*s.sigma+s.rate*tick*dt;
            if(s.pitch) delta=std::round(delta/s.pitch)*s.pitch;
        }
        queue[index%129]=(tick*dt<s.cut) ? Packet{tick,l,r,p.lift,delta,read} : Packet{};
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
    Packet arrived{};
    int count=0,used=0;
    struct Snapshot { double t=0.,load=0.; };
    std::array<Snapshot,2048> history{};
    double wanted=0.,goal=0.,confirmed=0.,observed=0.,lift=0.,velocity=0.;
    double epoch=0.,base=0.,rate=0.;
    int stage=0;
    bool missing=false,limit=false,lost=false;

    static double integral(double u) { return u*u*u*(1.-.5*u); }
    static double smooth(double u) { return u*u*(3.-2.*u); }
    static double fifth(double u) { return u*u*u*(10.+u*(-15.+6.*u)); }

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
        if(stage<1 || m.tick*dt<c.start) return;

        if(load>=c.lowest) {
            double a=left.requested(c,look,missing);
            double b=right.requested(c,look,missing);
            wanted=max(wanted,max(a,b));
            if(wanted>c.limit) limit=true;
            goal=max(pressure,min(wanted,c.limit));
        }
        if(stage==1 && now>=c.start+c.ease) {
            bool detected=(c.arm==1. ? (m.optic && observed>=c.distance) :
                           c.arm==2. ? (ready && change<=c.mindelta) : lift>=c.timed);
            if(detected && load>=c.lowest) {
                confirmed=now;
                stage=2;
            }
        }
    }

public:
    explicit Pickup(const Routine& c) : c(c) {
        require(whole(c.arm,0,3) && whole(c.style,0,2)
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
        if(stage>0 && (j-used)*dt>c.shutdown) {
            lost=true;
            advance(-1,now);
        }
        if(stage==2 && now>=confirmed+c.settle) advance(3,now);
        if((stage==1 || stage==2) && lift>=c.stroke) advance(-1,now);

        if(stage!=0) {
            // Never ask for a squeeze beyond the explicit task ceiling.
            // This law is specific to loading. It makes no claim about
            // reducing force safely in flight or after data loss.
            if(stage>0) pressure=min(goal,max(pressure,l.target)+dt*c.rise);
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
        path.lift=lift;
    }
    void report(Capture& p) const {
        p.stage=stage; p.taken=used*dt; p.fresh=count;
        p.indicated=observed;
        p.read_shear_a=left.sensor.shear; p.read_shear_b=right.sensor.shear;
        p.read_zone_a=left.sensor.local; p.read_zone_b=right.sensor.local;
        p.read_normal_a=left.sensor.press; p.read_normal_b=right.sensor.press;
        p.bound_a=left.bound; p.bound_b=right.bound;
        p.wanted=wanted; p.clipped=limit; p.missing=missing; p.lost=lost;
    }
private:
    double pressure=0.;
};
} // namespace touch
