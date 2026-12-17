#pragma once
#include "measure.hpp"

namespace study {
struct Intent {
    double target=0.;
    bool opening=false;
    double correction=0.;
};
struct Servo {
    const Law& c;
    int update=0;
    double anchor=0.,x=0.,previous=0.,velocity=0.,mean=0.,corrected=0.,iq=0.;
    double ii=0.,id=0.,wanted=0.,iv=0.,want_v=0.,last_f=0.,demand=0.,error=0.;
    double previous_time=-1.,near=0.;
    double dg_ref=0.,dg_since=1e9;
    bool valid=false;
    explicit Servo(const Law& law) : c(law) {
        require(whole(c.dc,0,1) && c.kt>0. && c.phase_L>0. && c.phase_R>0. &&
                c.ki>=0. && c.max_I>0. && c.mpr>0. && c.newton_A>0. && c.bus>0. &&
                whole(c.outer,1,100) && c.fc>0. && c.alpha>0. && c.alpha<=1. &&
                c.max_speed>0. && c.integ_limit>0. && c.voltage_limit>0. &&
                c.voltage_limit<=1. && c.slew>0. &&
                c.dither>=0. && c.dither<=c.max_I && c.dither_hz>=0. &&
                c.dither_hz<.5*fs && c.dither_end>c.dither_start &&
                c.near_rate>0. && c.near_speed>0. && c.near_newton<c.far_newton,
                "invalid estimates");
        require(whole(c.rx_grid,2,24) && whole(c.rx_dec,1,100) && c.rx_gerr>0. && c.rx_gtime>=0. &&
                c.dg_hold>=0. && c.dg_eps>0. && c.dg_ramp>=0.,"invalid embed2 fields");
    }
    #include "motion.inc"
    // learn copy: memory-bank state (play operators and first-order lags).
    double bplay[3]{},blag[3]{},btime=-1.;
    double estimate(const Readings& r) {
        if(c.bank==0.)
            return c.load_scale*(r.raw-c.tare-c.temp_gain*r.temperature-
                            c.cross*r.side)-c.tip*r.accel;
        const double s=r.raw,half[3]={.05,.1,.2},lag[3]={.03,.3,1.};
        if(btime<0.) for(int k=0;k<3;++k) {bplay[k]=s;blag[k]=s;}
        const double span=btime<0. ? 0. : r.time_force-btime;
        btime=r.time_force;
        const double coef[6]={c.bk3,c.bk4,c.bk5,c.bk6,c.bk7,c.bk8};
        double f=c.bk0*s+c.bk1*s*s+c.bk2;
        for(int k=0;k<3;++k) {
            bplay[k]=clamp(bplay[k],s-half[k],s+half[k]);
            blag[k]+=-std::expm1(-span/lag[k])*(s-blag[k]);
            f+=coef[k]*(bplay[k]-s)+coef[3+k]*(blag[k]-s);
        }
        if(c.nn!=0.) {
            #include "nn.inc"
            const double in[9]={s,s*s,bplay[0]-s,bplay[1]-s,bplay[2]-s,
                                blag[0]-s,blag[1]-s,blag[2]-s,f};
            double z[9],out=0.;
            for(int i=0;i<9;++i) z[i]=clamp((in[i]-P[i])/P[9+i],-c.nn_limit,c.nn_limit);
            for(int j=0;j<16;++j) {
                double a=P[162+j];
                for(int i=0;i<9;++i) a+=z[i]*P[18+16*i+j];
                out+=std::tanh(a)*P[178+j];
            }
            out=(out+P[194])*P[195]+P[196];
            // Bounded authority: the learned correction may not exceed nn_clamp N.
            f+=clamp(out,-c.nn_clamp,c.nn_clamp);
        }
        return f-c.tip*r.accel;
    }
    // Baseline feedback in force with velocity damping. The only measured
    // position is the delayed shaft angle. Integral action loads the spring.
    void outer(const Readings& r,const Intent& u,int tick) {
        if(!tick) anchor=r.angle;
        x=(r.angle-anchor)*c.mpr;
        double elapsed=c.outer*dt;
        if(tick) {
            velocity+=c.alpha*((x-previous)/elapsed-velocity);
        }
        previous=x;
        if(r.time_force<0.) return;
        if(r.time_force>previous_time) {
            double span=valid ? r.time_force-previous_time : elapsed;
            previous_time=r.time_force;
            corrected=estimate(r);
            mean+=-std::expm1(-tau*c.fc*span)*(corrected-mean);
            valid=true;
        }
        if(!valid) return;
        if(c.mode>=3.) {shaped(u,elapsed);return;}
        double set=u.target,err=set-mean;
        double step=err*elapsed;
        double delta=clamp(c.kp*err,-c.kd*c.max_speed,c.kd*c.max_speed);
        double velocity_ref=0.;
        if(set>0. && set<=.06 && !u.opening) {
            velocity_ref=c.seek*clamp(err/max(.0098,set*.50),-1.,1.);
            delta*=.20;
        }
        double target=set+delta+c.kd*velocity_ref+iv;
        if(!u.opening && (c.mode<2. || mean>.004 || set>.060) && abs(target)<c.newton_A*c.max_I)
            iv=clamp(iv+c.ki*step,-c.integ_limit,c.integ_limit);
        if(u.opening) {
            iv=0.;
            velocity_ref=clamp(-x*80.,-c.leave,c.leave);
            target=c.kd*velocity_ref;
        }
        demand=target-c.kd*velocity;
        want_v=velocity_ref+delta/c.kd;
        double friction=0.;
        if(c.mode>=1.) {
            friction=(c.coulomb+c.traction*max(set,mean))*
                     std::tanh((demand-set)/max(.08,c.coulomb*.3));
            demand+=friction+c.drag*velocity;
        }
        double goal=clamp(demand/c.newton_A,-c.max_I,c.max_I);
        wanted=clamp(goal,wanted-c.slew*elapsed,wanted+c.slew*elapsed);
        error=err;
        last_f=set;
    }
    Power control(const Readings& r,const Intent& u,int tick,Log& z) {
        if(update==0) outer(r,u,tick);
        if(++update>=c.outer) update=0;
        const double electrical=r.angle*c.pairs+c.offset;
        const Vector axis=c.dc?Vector{1.,0.}:Vector::axis(electrical);
        const Vector direct=Vector{axis.b,-axis.a};
        iq=r.phase.dot(axis);
        double direct_i=r.phase.dot(direct);
        double vibration=0.;
        // embed2: dither gate. With dg_on the dither runs only for dg_hold s
        // after the request last moved by more than dg_eps (own command history).
        if(abs(u.target-dg_ref)>c.dg_eps) {dg_ref=u.target;dg_since=0.;}
        else dg_since+=dt;
        const double gate=!c.dg_on ? 1. : dg_since<c.dg_hold ? 1. :
            c.dg_ramp>0. ? max(0.,1.-(dg_since-c.dg_hold)/c.dg_ramp) : 0.;
        if(c.dither && !u.opening && valid) {
            double amp=gate*c.dither*clamp((u.target-c.dither_start)/
                                     (c.dither_end-c.dither_start),0.,1.);
            vibration=amp*std::sin(tau*c.dither_hz*(tick*dt)+c.dither_rad);
        }
        double set=clamp(wanted+u.correction+vibration,-c.max_I,c.max_I);
        // The independent winding budget still trips. Remove sustained
        // torque against stiction after the command stops changing.
        if(c.hold_A>0. && !u.opening && dg_since>c.hold_delay)
            set=clamp(set,-c.hold_A,c.hold_A);
        double err=set-iq;
        double limit=c.voltage_limit*(c.dc?1.:1./touch::root3);
        double bus=r.power>1.?r.power:c.bus;
        double speed=clamp(velocity,-c.max_speed*2.,c.max_speed*2.)/c.mpr;
        double bemf=c.kt*(c.dc?1.:2./3.)*speed;
        const double gain=min(.36/dt,c.current_band*tau);
        double p=c.phase_L*gain;
        double increment=min(.16,dt*gain)*c.phase_R;
        double q=c.phase_R*set+p*err+ii+bemf;
        double d=-p*direct_i+id;
        double amp=std::sqrt(q*q+d*d);
        if(amp>bus*limit) {
            const double factor=bus*limit/amp;
            q*=factor;d*=factor;
            z.saturate=1.;
        } else {
            ii=clamp(ii+increment*err,-.45*bus,.45*bus);
            id=clamp(id-increment*direct_i,-.45*bus,.45*bus);
        }
        z.request=u.target;z.q_adc=iq;z.amps=set;z.estimated=mean;
        z.sensed=r.raw;z.feedback=demand;z.encoder=x;z.velocity=velocity;
        z.desired_x=point;z.desired_v=want_v;z.raw_angle=r.angle;z.available=valid;
        z.estimate_age=valid ? tick*dt-previous_time : -1.;
        z.shear=r.side;
        z.rx_ff=rx_last;z.rx_off=rx_off;z.dgate=vibration;
        return {(axis*q+direct*d)*(1./bus),!valid};
    }
};
struct Candidate {
    Motor motor;
    Instruments instruments;
    Servo servo;
    int tick=0;
    explicit Candidate(const Program& p)
       :motor(p),instruments(p),servo(p.law){}
    Log step(Frame u) {
        Log z{};
        const Intent intent{u.target,u.withdraw!=0.,u.current};
        const Power out=servo.control(instruments.latest,intent,tick,z);
        motor.advance(u,out,z);
        instruments.collect(tick,u,motor,z);
        ++tick;
        return z;
    }
};
} // namespace study
