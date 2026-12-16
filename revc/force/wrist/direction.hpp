#pragma once
#include <algorithm>
#include <cmath>
#include <istream>
#include <stdexcept>

// Host-side local tool. The only physical signals it can read are samples
// of relative position, current and force measured behind the surface.
namespace stylus {
constexpr double frame=.00005;
inline double square(double x){return x*x;}
inline double cap(double x,double a){return std::clamp(x,-a,a);}
inline double quantize(double x,double lsb){
    return lsb>0.?std::nearbyint(x/lsb)*lsb:x;
}
inline double pole(double hz){
    return -std::expm1(-6.2831853071795864769*frame*hz);
}
struct Plan {
#define Q(name,v) double name=v;
#include "seek.def"
#undef Q
    void read(std::istream& in) {
#define Q(name,v) if(!(in>>name) || !std::isfinite(name))throw std::invalid_argument(#name);
#include "seek.def"
#undef Q
        if(!(suspension>0. && force_constant>0. && resistance>0. && lag>0. &&
             shunt_gain>=0. && speed_hz>0. && sensor_hz>0. && kp>=0. && ki>=0. &&
             speed_gain>=0. && follow>0. && poke>0. && launch>=0. && capture>=0. && free_limit>=0. && arrival>0. && clear<0. &&
             k_position>0. && d_position>0. && retract_speed>0. && pull>0. &&
             ceiling>0. && bus>0. && max_x>0. && max_contact>0. && max_age>0. &&
             max_current>=ceiling && rule>=0. && rule<=3. && rule==int(rule) &&
             advance>=0. && count>0. && count<=20. && count==int(count) &&
             anticipate>=0. && anticipate<1.5 &&
             reference>=-1. && knee>0. && transition>0. && reduced>=0. &&
             i_multiplier>=0. && quiet>0. && derivative>=0. &&
             (prefilter==0. || prefilter==1.) && (conditional==0. || conditional==1.)))
            throw std::invalid_argument("tool mandate");
    }
};
struct Reading {
    double position=0.,amps=0.,force=0.;
    int serial=0;
};
struct Action {
    double target=0.; // negative asks to clear the object, zero parks the tool
    int fault=0;      // external perturbation, invisible to the servo
};
struct Servo {
    Plan plan{};
    int phase=0,confirm=0,last=0,arrived=-1,start=0;
    double speed=0.,previous=0.,goal=0.,estimate=0.,integral=0.;
    double command=0.,effort=0.,speed_weight=0.,force_weight=0.;
    double force_rate=0.,slower=0.,slow_target=0.;
    void prepare(std::istream& in) {
        plan.read(in);
        speed_weight=pole(plan.speed_hz);
        force_weight=pole(plan.sensor_hz);
    }
    double compute(const Reading& r,double target,int j) {
        const auto& c=plan;
        double pos=r.position;
        speed+=speed_weight*((j?(pos-previous)/frame:0.)-speed);
        previous=pos;
        double fresh_value=r.force-c.zeroed;
        force_rate+=force_weight*(force_weight*(fresh_value-estimate)/frame-force_rate);
        estimate+=force_weight*(fresh_value-estimate);
        slower+=frame/(frame+c.quiet)*(estimate-slower);
        bool fresh=r.serial!=last;
        last=r.serial;
        if(target<=0.) {
            int mode=target<0.?3:0;
            if(mode!=phase)goal=pos;
            phase=mode;
            integral=0.;confirm=0;
            double end=mode?c.clear:0.;
            double step=cap(end-goal,c.retract_speed*frame);
            goal+=step;
            effort=c.suspension*goal+c.k_position*(goal-pos)
                    +c.d_position*(step/frame-speed);
        } else {
            if(phase!=1 && phase!=2) {
                phase=1;start=j;goal=pos;integral=0.;confirm=0;
            }
            if(phase==1) {
                if(fresh)confirm=estimate>=c.arrival?confirm+1:0;
                if(confirm>=int(c.count)) {
                    phase=2;arrived=j;slow_target=0.;
                }
            }
            if(phase==1) {
                // Restrict position error while seeking. This limits the
                // energy stored in the requested spring on a stalled guide.
                double r=c.launch>0.?std::min(1.,(j-start+1)*frame/c.launch):1.;
                double desired=c.poke*r*r*(3.-2.*r);
                goal=std::min({goal+desired*frame,pos+c.follow,c.max_x});
                effort=c.suspension*goal+c.k_position*(goal-pos)
                        +c.d_position*(desired-speed);
            } else {
                // Force balance on the moving carriage. Feedforward at the
                // estimated displacement removes static guide spring force.
                // An optional slope correction uses only received positions.
                if(c.capture>0.) {
                    double r=std::min(1.,(j-arrived+1)*frame/c.capture);
                    target=std::min(target,c.arrival)+r*r*(3.-2.*r)*std::max(0.,target-c.arrival);
                }
                double diff=target-estimate;
                double f=c.suspension*(pos+speed*c.advance)+target-c.speed_gain*speed;
                if(c.rule==0.)effort=f;
                else {
                    if(c.rule==2.)goal=std::clamp(goal+cap(c.ki*diff/c.k_position,
                          c.retract_speed)*frame,-c.max_x,c.max_x);
                    if(c.rule==2.) {
                        effort=c.suspension*goal+c.k_position*(goal-pos)+target+
                                 c.kp*diff-c.d_position*speed;
                    } else {
                        double weight=c.reference<0.?1.+c.kp:c.reference;
                        double offset=0.,delta=0.;
                        if(c.prefilter) {
                            // Allocate planned effort separately from feedback
                            // correction. Their sum is invariant before any
                            // saturation with fixed gains and no scheduling.
                            double step=frame*c.ki/(1.+c.kp)*(target-slow_target);
                            slow_target+=step;
                            delta=(1.+c.kp-weight)*step;
                            offset=(1.+c.kp-weight)*slow_target;
                        }
                        double request=f+(weight-1.)*target-c.kp*estimate-c.derivative*force_rate+offset;
                        double factor=1.;
                        if(c.rule==3.) {
                            // Reduce the pressure gain as the backing supports
                            // the disk. Do not trust this inferred knee blindly.
                            double q=std::clamp((std::max(slower,estimate)-c.knee)/c.transition,0.,1.);
                            q=q*q*(3.-2.*q);
                            request+=q*(f+c.reduced*diff-request);
                            factor=1.+q*(c.i_multiplier-1.);
                        }
                        if(j==arrived && c.conditional==1.)
                            integral=cap(command*c.force_constant-request,c.pull);
                        double next=cap(integral+c.ki*diff*frame*factor-delta,c.pull);
                        if(diff*(request+next)<=0. ||
                           std::abs(request+next)<c.ceiling*c.force_constant)integral=next;
                        effort=request+integral;
                    }
                }
            }
        }
        if(c.free_limit>0. && (phase==1 || phase==2)) {
            double max_push=c.suspension*pos+c.free_limit+c.d_position*(c.poke-speed);
            effort=std::min(effort,max_push);
        }
        double previous_command=command;
        command=cap(effort/c.force_constant,c.ceiling);
        double lead=c.anticipate*c.lag*(command-previous_command)/frame;
        // With the velocity term set to zero, back EMF adds damping.
        return cap(c.resistance*command+c.shunt_gain*(command-r.amps)+lead,c.bus);
    }
};

// Separate coarse authority for the local bridge. It can veto motion but
// cannot prove a correct force from shared measurements. External higher
// level permission and heartbeat are represented here by the grant input.
struct Bounds {
    int last=0,changed=0,denied=-1;
    unsigned reason=0;
    void check(const Plan& p,int j,const Reading& r,bool grant,
               double target,double requested,double measured,double cmd) {
        if(denied>=0)return;
        if(!grant)reason|=1;
        if(r.serial<last || r.serial>last+1)reason|=2;
        if(last!=r.serial){changed=j;last=r.serial;}
        if((j-changed)*frame>p.max_age || (j*frame>p.max_age && !r.serial))reason|=4;
        if(!(std::abs(r.position)<=p.max_x))reason|=8;
        if(!(std::abs(r.force)<=p.max_contact))reason|=16;
        if(!(std::abs(r.amps)<=p.max_current))reason|=32;
        if(!(target<=p.max_contact && target>=-1. && std::abs(requested)<=p.bus &&
             std::abs(cmd)<=p.ceiling))reason|=64;
        if(!(std::abs(measured-requested)<=.001))reason|=128;
        if(reason)denied=j;
    }
};
} // namespace stylus
