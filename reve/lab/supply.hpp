#pragma once
// Central capacitor with a signed or unidirectional Thevenin supply and an
// optional hysteretic braking element. Losses at individual drives are separate.
namespace assembly {
struct Network {
    double voc,resistance,capacity,accept,brake,on,off,delay,disable;
};
struct Status {
    double elapsed,volts,low,high,source_max,source_min,dump_max,forward,backward,
       copper,dump,stored,branches,positive,negative,coupling_J,max_difference,
       time_on,closures,first,last,highest,contact,over,low_at,high_at;
};
struct Sample {
    double end,volts,source,demand,dump,low,high,enabled;
};
struct Flow {
    double volts,inlet,waste;
};
struct Central {
    Network n{};
    Status s{};
    double earliest=-1.,low=0.,high=0.,draw=0.,brake=0.,net=0.,busy=0.;
    bool on=false;
    void reset(Network cfg) {
        n=cfg;
        s.volts=s.low=s.high=low=high=n.voc;
        s.over=s.first=s.last=s.contact=s.low_at=s.high_at=-1.;
    }
    void compare(double time) {
        if(n.brake<=0. || time+1.e-15>=n.disable) {on=false;earliest=-1.;return;}
        bool change=on?s.volts<=n.voc+n.off:s.volts>=n.voc+n.on;
        if(!change){earliest=-1.;return;}
        if(earliest<0.)earliest=time+n.delay;
        if(time+1.e-15<earliest)return;
        on=!on;earliest=-1.;
        if(on) {
            ++s.closures;
            if(s.first<0.)s.first=time;
            if(s.last>=0.)s.highest=std::max(s.highest,1./(time-s.last));
            s.last=time;
        }
    }
    // Predictor uses the observed branch endpoints. The corrector uses
    // signed charge delivered over the step and solves the same equation.
    Flow solve(double dt,double load)const {
        if(n.resistance==0.)return {n.voc,load,0.};
        double g=on?1./n.brake:0.;
        double h=.5*dt/n.capacity;
        double k=1.+h*g;
        // x=(s.volts+h*(Iin-load))/(1+h*G). Solve Iin=(Voc-x)/R.
        double I=(k*n.voc-s.volts+h*load)/(n.resistance*k+h);
        if(!n.accept)I=std::max(0.,I);
        double mid=(s.volts+h*(I-load))/k;
        return {mid,I,g*mid};
    }
    void update(double dt,double end,double applied,double load,double pos,double neg) {
        Flow out=solve(dt,load);
        double v=out.volts,i=out.inlet,j=out.waste;
        double after=2.*v-s.volts;
        double diff=(applied-v)*load*dt;
        s.max_difference=std::max(s.max_difference,std::abs(applied-v));
        s.coupling_J+=diff;
        s.elapsed=end;
        s.volts=after;
        if(after<s.low){s.low=after;s.low_at=end;}
        if(after>s.high){s.high=after;s.high_at=end;}
        double current=i;
        if(n.resistance>0.) {
            current=(n.voc-after)/n.resistance;
            if(!n.accept)current=std::max(0.,current);
        }
        s.source_max=std::max({i,current,s.source_max});
        s.source_min=std::min({i,current,s.source_min});
        if(on)s.dump_max=std::max({j,(2.*v-after)/n.brake,after/n.brake,s.dump_max});
        s.forward+=dt*std::max(0.,i)*n.voc;
        s.backward+=dt*std::max(0.,-i)*n.voc;
        s.copper+=dt*i*i*n.resistance;
        s.dump+=dt*j*v;
        s.stored=.5*n.capacity*(s.volts-n.voc)*(s.volts+n.voc);
        s.branches+=dt*load*applied;
        s.positive+=dt*pos*applied;
        s.negative+=dt*neg*applied;
        s.time_on+=dt*on;
        if(after>47. && s.over<0.)s.over=end;
        if(after>n.voc+n.on && s.contact<0.)s.contact=end;
        low=std::min(after,low);high=std::max(after,high);
        draw+=dt*i;brake+=dt*j;net+=dt*load;busy+=dt*on;
    }
    Sample finish(double period) {
        Sample a{s.elapsed,s.volts,draw/period,net/period,brake/period,low,high,busy/period};
        low=high=s.volts;
        draw=brake=net=busy=0.;
        return a;
    }
};
}
