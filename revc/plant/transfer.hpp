#pragma once
#include "servo.hpp"
#include <cstdint>
#include <stdexcept>
#include <cmath>
#include <algorithm>

// Software experiment for one already supported output. No interface to
// physical brake wiring. The caller must model independent load support.
namespace support {
struct Sample {
    double Nm=0.;
    int arrived=-1;
    bool overflow=false;
    bool fresh(int now) const {
        return std::isfinite(Nm) && arrived>=0 && arrived<=now && now-arrived<=7500 && !overflow;
    }
};
struct Control {
    // 0 removes support at the start of the ramp. 1 uses a timer.
    // 2 requires matching support and link readings over a stable interval.
    // 3 also checks continuity of the total load during the full transfer.
    int mode=3,err=0,healthy=0,asked=-1,abort=-1,opened=-1;
    int inspected=-1,updated=-1;
    int start=144000,ramp=1800000,release=180000;
    double expected=17.28,allowed=21.,reference=0.,goal=0.,adjustment=0.;
    bool ready=false,latch=false,carry_ended=false;
    // Call on every fixture tick. A stop or closure is irreversible even
    // when the input goes healthy again before the next servo update.
    bool carrying(int tick,bool grant,bool live,bool current_ok,bool closed,int minimum,int limit) {
        if(abort<0 || opened<0 || err!=2 || carry_ended) return false;
        int elapsed=tick-abort;
        if(!grant || !live || !current_ok || elapsed<0 || minimum<0 || limit<minimum ||
            elapsed>=limit || (closed && elapsed>=minimum)) carry_ended=true;
        return !carry_ended;
    }
    void stop(int tick,int code) {
        if(!latch) {latch=true;err=code;abort=tick;}
        ready=false;
    }
    void inspect(int tick,bool armed,bool current_ok,bool supported,bool motion,
                 const Sample& seat,const Sample& link) {
        if(latch || tick<start) return;
        if(tick<=inspected || (mode>=2 && tick>start &&
             (tick-inspected!=1800 || updated<start || tick-updated>18000))) {
            stop(tick,9);return;
        }
        inspected=tick;
        if(!armed || !current_ok) {stop(tick,1);return;}
        if(mode>=2) {
            if(!seat.fresh(tick) || !link.fresh(tick)) {stop(tick,2);return;}
            if(opened<0 && !supported) {stop(tick,3);return;}
            if(opened<0 && motion) {stop(tick,4);return;}
            if(mode==3 && opened<0) {
                // At rest the load is split between the support and the
                // shaft. Require two simultaneous acquisitions to agree.
                if(link.arrived!=seat.arrived ||
                   (tick>start && std::abs(seat.Nm+link.Nm-goal)>.03*goal))
                    {stop(tick,8);return;}
            }
        }
    }
    // Supervisory task at 2 kHz. Keep voltage, permission and sample
    // validity tests on faster independent paths.
    double update(int tick,const Sample& seat,const Sample& link) {
        if(latch || tick<start) return 0.;
        if(inspected!=tick || (updated<0 ? tick!=start : tick-updated!=18000)) {
            stop(tick,9);return 0.;
        }
        updated=tick;
        if(tick==start) {
            goal=mode>=2 ? seat.Nm : expected;
            if(mode>=2 && (std::abs(link.Nm)>.2 || goal<4. || goal>allowed)) {
                stop(tick,5);return 0.;
            }
        }
        double fraction=servo::move(tick-start,ramp,1.).q;
        if(mode>=2 && opened<0 && tick>=start+ramp) {
            // The support carries the difference while the joint is still.
            // Keep a deliberately bounded trim for dry static friction.
            if(asked<0) adjustment=std::clamp(adjustment+.08*seat.Nm,-.22*goal,.22*goal);
            bool light=std::abs(seat.Nm)<=.04*goal;
            bool matched=std::abs(link.Nm-goal)<=.05*goal &&
                         std::abs(link.Nm+seat.Nm-goal)<=.03*goal;
            if(light && matched) ++healthy;
            else if(asked<0) healthy=0;
            else {stop(tick,6);return 0.;}
        }
        if(asked<0 && ((mode==0) || (mode==1 && tick>=start+ramp) ||
                       (mode>=2 && healthy>=11))) asked=tick;
        if(asked<0 && tick>start+ramp+900000) {stop(tick,7);return 0.;}
        ready=asked>=0;
        reference=std::clamp(goal*fraction+adjustment,0.,1.2*allowed);
        return reference;
    }
};
} // namespace support
