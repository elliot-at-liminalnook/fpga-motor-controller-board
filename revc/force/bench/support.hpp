#pragma once
// Included inside namespace touch in pickup.hpp.

// An online experiment that never needs to name the surface material.
// At slow arm speed a flat tangential force can indicate a powered
// lift or sliding on the table. Increase the pressure while continuing
// slowly. If the load rises again, it was too early to accelerate.
struct TestLift {
    int count=0;
    double max_delta=0.,time=0.,level=0.,grip=0.,mu=0.,start=0.;
    bool active=false,passed=false,resolved=false;

    bool evaluate(const Routine& c,double now,double hand,double normal,double load,
                  double change,double look,double& wanted) {
        if(passed) return true;
        max_delta=max(max_delta,change);
        // Establish the initial load slope before comparing an assumed
        // plateau with noise. The hand coordinate is the commanded pose.
        if(!resolved && hand>=3.*c.slack*c.explore) {
            double rise=load*c.slack*c.explore/hand;
            resolved=rise>=c.confidence*c.noise;
        }
        if(c.confidence && !resolved) return false;
        bool flat=change<=max(c.noise,c.flat*max_delta);
        if(normal<=.05 || load<c.lowest) return false;
        if(mu>0.) wanted=max(wanted,c.reserve*(.5*load+look)/mu);
        if(active && now>=time+c.test_wait && hand>=start+.8*c.explore*c.test_wait) {
            if(load>level+max(c.noise,c.verify*level)) {
                active=false;
            } else if(normal>=grip*(1.+.7*c.test_step) && load>=level*(1.-c.verify)) {
                if(c.slope_check && change>c.slope_check*max_delta) return false;
                passed=true;
                return true;
            } else if(now>=time+2.*c.test_wait) active=false;
        }
        if(!active && flat) {
            if(mu && normal*mu>.5*load*(1.+.6*c.test_step)) {
                passed=true;
                return true;
            }
            active=true;
            ++count;
            level=load;
            grip=normal;
            start=hand;
            time=now;
            double z=max(c.fallback,.5*load/normal);
            mu=mu ? min(mu,z) : z;
            wanted=max({wanted,grip*(1.+c.test_step),c.reserve*.5*load/mu});
        }
        return false;
    }
};

struct Rescue {
    double reference=0.,expected=0.,baseline=0.,failing=0.,last=-10.,initial=0.;
    double begin=0.,start_normal=0.,shortfall=0.;
    int triggers=0,code=0;
    bool rejected=false;
    // Known quintic trajectory acceleration at sensor time, including
    // nonzero starting velocity. This assumes the arm follows its plan.
    static double accel(double t,double distance,double v,double period) {
        double u=clamp(t/period,0.,1.);
        return 60.*distance* u*(1.-u)*(1.-2.*u)/sq(period)
                + v*u*(-36.+u*(96.-60.*u))/period;
    }

    void update(const Routine& c,int stage,const Packet& m,double interval,double load,
                double normal,double epoch,double base,double rate,double& wanted) {
        if(!c.rescue) return;
        double t=m.tick*dt;
        if(stage==2 || (stage>=3 && t<epoch)) {
            reference=reference ? reference+.18*(load-reference) : load;
            if(m.optic) baseline=m.travel;
            return;
        }
        if(stage<3 || reference<c.lowest) return;
        if(c.learn && stage==4 && !triggers && t>=epoch+c.continuation+.01 &&
           (!c.lock_time || t<epoch+c.continuation+c.lock_time) &&
           abs(load-reference)<.08*reference) {
            reference+=(load-reference)*(1.-std::exp(-interval/c.learn));
        }
        expected=reference*(1.+accel(t-epoch,c.up-base,rate,c.continuation)/9.80665);
        bool low=load<expected*(1.-c.deficit);
        failing=low ? failing+interval : 0.;
        bool moved=m.optic && (m.travel>baseline+c.motion);
        // At rest a persistent small load deficit accumulates into a
        // measurable downward velocity. Ignore short biases around zero.
        if(c.impulse && stage==4 && t>=epoch+c.continuation+.04)
            shortfall=clamp(shortfall+interval*9.80665*((expected-load)/reference-c.tolerance),0.,.1);
        bool fall=c.impulse && shortfall>=c.impulse && load<expected*(1.-c.tolerance);
        int event=((fall || (failing>=c.min_time && low))?1:0)|(moved?2:0);
        event&=int(c.rescue);
        if(!event) return;
        if(t<last+c.repeat) {
            if((event&1) && t<=last+c.refit && load>=.18*reference) {
                double n=min(start_normal,normal);
                double adjust=n*c.catch_gain*max(reference,expected)/load;
                wanted=max(wanted,min(adjust,initial*c.catch_limit));
            }
            return;
        }
        if(normal<.1 || load<.18*reference || expected<c.lowest) {
            rejected=true;
            return;
        }
        if(!triggers) initial=normal;
        start_normal=normal;
        if(m.optic) baseline=m.travel;
        ++triggers;
        shortfall=0.;
        code=event;
        last=t;
        double factor=(event&1) ? (c.catch_gain*max(reference,expected)/load) : c.catch_step;
        wanted=max(wanted,min(normal*factor,initial*c.catch_limit));
    }
};
