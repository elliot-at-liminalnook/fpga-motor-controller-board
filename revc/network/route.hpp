// Executable offline proposal. The independent stop, identity binding,
// calibration, grant, support proof and disciplined clock are modeled inputs.
#pragma once
#include "message.hpp"
#include <array>
#include <algorithm>
#include <cmath>

namespace transport {
constexpr u64 interval=1000,lookahead=2000,minimum_lead=1050,lease=5000;
enum class Loss : unsigned {release,damp,hold};
enum class State : unsigned {blocked,waiting,tracking,fallback};
enum class Cause : unsigned {initial,clear,stop,power,sensor,support,clock,deadline,expired,gap,continuity};
enum class Admit : unsigned {ok,type,authority,epoch,order,late,early,range,capacity,path,integrity};
struct Limits {
    unsigned axis=0,profile=0,mode=0;
    Loss loss=Loss::release;
    double qmax=0.,wmax=0.,amax=0.,tau_max=0.,slew=0.,kp=0.,kd=0.;
    double first_error=0.;
    u64 backup=0;
    bool valid() const {
        if(!axis || axis>254 || !profile || profile>254 || !mode || mode>4 ||
           unsigned(loss)>2 || backup>1000000 || (loss!=Loss::release && !backup))return false;
        for(double x : {qmax,wmax,amax,tau_max,slew,kp,kd,first_error})
            if(!(x>0. && x<=1.e9))return false;
        return true;
    }
};
struct Health {
    u64 session=0;
    bool identity=false,analog=false,feedback=false,power=false,support=false;
    bool timing=false,hard=false,manual=false;
    double measured=0.;
};
struct Reference {
    double q=0.,w=0.,tau=0.,stiffness=0.,damping=0.;
    bool enabled=false;
    u64 applied=0;
};

struct Segment {
    // q(s)=q0+s*(a+s*(b+s*c)), s in [0,1], SI output units.
    double q0,a,b,c;
    static constexpr double dt=.001;
    Segment(const Message& u,const Message& v) {
        q0=double(u.position)*1.e-6;
        double change=(double(v.position)-double(u.position))*1.e-6;
        a=double(u.rate)*1.e-9;
        double end=double(v.rate)*1.e-9;
        b=3.*change-2.*a-end;c=-2.*change+a+end;
    }
    double position(double s) const {return q0+s*(a+s*(b+s*c));}
    double rate(double s) const {return (a+s*(2.*b+3.*c*s))/dt;}
    double acceleration(double s) const {return (2.*b+6.*c*s)/(dt*dt);}
    bool good(const Limits& l) const {
        // The four cubic Bezier controls enclose the entire position
        // curve. Bound speed at both ends and any interior extremum.
        for(double v:{q0,q0+a/3.,q0+(2.*a+b)/3.,q0+a+b+c})
            if(std::abs(v)>l.qmax)return false;
        for(double s:{0.,1.})
            if(std::abs(rate(s))>l.wmax || std::abs(acceleration(s))>l.amax)return false;
        if(c!=0.) {
            double s=-b/(3.*c);
            if(s>0. && s<1. && std::abs(rate(s))>l.wmax)return false;
        }
        return true;
    }
};

struct Axis {
    struct Command {Message msg{};u64 cutoff=0;};
    Limits limit{};
    State state=State::blocked;
    Cause cause=Cause::initial;
    // Install a durable high-water mark before granting a new session.
    u64 highest=0,start=0,previous=0,prior=0,number=0,target=0,timeout=0,robot_timeout=0;
    bool released=false,seen=false;
    Command live{};
    std::array<Command,4> queued{};
    unsigned used=0;
    Reference output{};
    bool awaiting_support=false;
    explicit Axis(Limits l,u64 watermark=0):limit(l),highest(watermark) {}
    void block(Cause why) {
        state=State::blocked;cause=why;used=0;live={};output={};released=false;
        awaiting_support=limit.loss==Loss::hold;
    }
    static bool addable(u64 t,u64 extra) {return t<=~u64(0)-extra;}
    void loss(Cause why,u64 local,double measured) {
        if(state==State::tracking && limit.loss!=Loss::release && addable(local,limit.backup)) {
            state=State::fallback;cause=why;used=0;
            bool hold=limit.loss==Loss::hold;
            timeout=local+limit.backup;
            output={hold?measured:0.,0.,0.,hold?limit.kp:0.,limit.kd,true,live.msg.number};
            awaiting_support=hold;
        } else block(why);
    }
    bool in_range(const Message& m) const {
        if(std::abs(double(m.position))>limit.qmax*1.e6 ||
           std::abs(double(m.rate))>limit.wmax*1.e6 ||
           std::abs(double(m.torque))>limit.tau_max*1.e6)return false;
        // No hidden second demand in fields outside the active mode.
        if(limit.mode==1)return !m.position && !m.rate && !m.first && !m.second;
        if(limit.mode==2)return !m.position && !m.first && m.second>0;
        return limit.mode==4 || m.first>0;
    }
    bool linked(const Message& a,const Message& b) const {
        if(std::abs(double(a.torque)-double(b.torque))>limit.slew*1000.)return false;
        if(limit.mode==2)return std::abs(double(a.rate)-double(b.rate))<=limit.amax*1000.;
        if(limit.mode<3)return true;
        return Segment(a,b).good(limit);
    }
    Admit accept(const byte* data,std::size_t size,u64 now,u64 local) {
        Message m;
        if(!read(data,size,m))return Admit::integrity;
        if(m.kind!=1 || m.axis!=limit.axis || m.profile!=limit.profile ||
           m.flags!=limit.mode)return Admit::type;
        if(state!=State::waiting && state!=State::tracking)return Admit::authority;
        if(m.session!=highest)return Admit::epoch;
        if(m.number<=number || m.when<=target)return Admit::order;
        if(now<previous || local<prior || local>=timeout || now>=robot_timeout || m.when<=now ||
           m.when-now<minimum_lead)return Admit::late;
        if(m.when%interval || m.when-now>lookahead || m.when-start<lookahead ||
           !addable(local,lease) || !addable(m.when,lease))return Admit::early;
        if(!in_range(m))return Admit::range;
        if(used>=queued.size())return Admit::capacity;
        if(number) {
            const auto& old=used?queued[used-1].msg:live.msg;
            if(m.when-old.when>interval && limit.mode>=3 && old.rate)return Admit::path;
            if(!linked(old,m))return Admit::path;
        } else if(m.rate || m.torque)
            return Admit::path;
        // Issued two slots before execution. Delivery delays never add
        // time to its lease. Local expiration survives loss of bus time.
        queued[used++]={m,local+lease-(lookahead-(m.when-now))};
        number=m.number;target=m.when;
        return Admit::ok;
    }
    void advance(u64 now,u64 local,const Health& h) {
        // The real safety path must operate even if this code never runs.
        if(!limit.valid() || !h.identity || !h.analog || h.hard) {block(Cause::stop);return;}
        if(!h.feedback || !std::isfinite(h.measured) || std::abs(h.measured)>limit.qmax) {
            block(Cause::sensor);return;
        }
        if(!h.power) {block(Cause::power);return;}
        if(limit.loss==Loss::hold && !h.support) {block(Cause::support);return;}
        if(seen && (local<=prior || (state!=State::blocked && (local-prior>51 || local-prior<49)))) {
            block(Cause::deadline);return;
        }
        bool discontinuity=seen && (now<=previous || now-previous!=50);
        seen=true;prior=local;previous=now;
        if(state==State::blocked) {
            if(!h.manual)released=true;
            else if(released && h.timing && now%50==0 && h.session>highest &&
                    addable(local,lease) && addable(now,lease)) {
                state=State::waiting;highest=h.session;start=now;cause=Cause::clear;
                number=target=0;used=0;timeout=local+lease;robot_timeout=now+lease;released=false;
                awaiting_support=limit.loss==Loss::hold;
            } else released=false;
            return;
        }
        if(h.session!=highest) {block(Cause::stop);return;}
        if(state==State::fallback) {
            if(local>=timeout)block(Cause::expired);
            return;
        }
        if(!h.timing || discontinuity) {loss(Cause::clock,local,h.measured);return;}
        if(local>=timeout || now>=robot_timeout) {loss(Cause::expired,local,h.measured);return;}
        if(used && queued[0].msg.when<now) {loss(Cause::deadline,local,h.measured);return;}
        if(used && queued[0].msg.when==now) {
            if(queued[0].cutoff<=local) {loss(Cause::expired,local,h.measured);return;}
            if(limit.mode>=3 && state==State::waiting &&
               std::abs(double(queued[0].msg.position)*1.e-6-h.measured)>limit.first_error) {
                block(Cause::continuity);return;
            }
            live=queued[0];timeout=live.cutoff;robot_timeout=live.msg.when+lease-lookahead;--used;
            for(unsigned i=0;i<used;i++)queued[i]=queued[i+1];
            state=State::tracking;
        }
        if(state!=State::tracking)return;
        const auto& a=live.msg;
        bool have=used && queued[0].msg.when-now<=interval;
        if(!have && now>a.when && limit.mode>=3 && a.rate) {loss(Cause::gap,local,h.measured);return;}
        const auto& b=have?queued[0].msg:a;
        // After a missing stationary target, begin interpolation one
        // interval before the actual next target, not one after the last.
        double t=have?double(interval-(b.when-now))*.001:0.;
        auto linear=[&](double u,double v){return u+(v-u)*t;};
        double pos=double(a.position)*1.e-6,vel=double(a.rate)*1.e-6;
        if(have && limit.mode>=3) {
            Segment segment(a,b);
            pos=segment.position(t);vel=segment.rate(t);
        } else if(limit.mode==2)vel=linear(a.rate,b.rate)*1.e-6;
        output={pos,vel,linear(a.torque,b.torque)*1.e-6,linear(a.first,b.first)*limit.kp/65535.,
                linear(a.second,b.second)*limit.kd/65535.,true,a.number};
    }
};
}
