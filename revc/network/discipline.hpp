#pragma once
#include <cstdint>

namespace sync_test {
using Count=std::uint32_t;
using Wide=std::int64_t;

// Correction measured in 168 MHz clocks. Preserve a 4-clock boundary.
// Reserve two frames at both ends of each epoch for capture and the
// complete sample window. Adjust each intervening frame by at most 4.
constexpr int tick=8400,steps=20,period=tick*steps,usable=16;
constexpr int maximum_delay=1200; // qualified marker uncertainty in ns
constexpr int max_error=500,max_spacing=480; // clocks
constexpr int freeze=2;
constexpr Count healthy=7;
enum class Risk:unsigned { none,configuration,quality,session,epoch,spacing,local,phase,stale };
struct Marker {
    Count edge,status,uncertainty_ns;
    std::uint64_t session,epoch;
};
struct Plan {
    int units=0; // one unit = 4 clocks
    int at(int frame) const {
        if(frame<freeze || frame>=freeze+usable)return 0;
        int positive=units<0?-units:units;
        int n=frame-freeze;
        int change=(((n+1)*positive+8)/usable)-((n*positive+8)/usable);
        return units<0?-4*change:4*change;
    }
};

struct Discipline {
    std::uint64_t session,next;
    int shift;
    bool seen=false;
    Risk fault=Risk::none;
    Count prior=0,local_start=0;
    Plan trim{};
    Discipline(std::uint64_t serial,std::uint64_t first,int offset)
       :session(serial),next(first),shift(offset) {
        if(!session || !next || next==~std::uint64_t(0) || offset< -128 || offset>128 || offset%4)
            fail(Risk::configuration);
    }
    bool fail(Risk reason) {
        if(fault==Risk::none)fault=reason;
        trim={};return false;
    }
    // Called with the protected generation of the local ms boundary.
    // An independent clock/capture watchdog must cover a stopped CPU.
    bool load(Count reference,const Marker& p) {
        if(fault!=Risk::none)return false;
        if(p.status!=healthy || p.uncertainty_ns>maximum_delay)return fail(Risk::quality);
        if(p.session!=session)return fail(Risk::session);
        if(p.epoch!=next || next==~std::uint64_t(0))return fail(Risk::epoch);
        if(seen) {
            if(reference-local_start!=Count(period+4*trim.units))return fail(Risk::local);
            if(p.edge-prior-Count(period-max_spacing)>Count(2*max_spacing))
                return fail(Risk::spacing);
        }
        Count displacement=p.edge-reference+Count(shift+max_error);
        if(displacement>Count(2*max_error))return fail(Risk::phase);
        int delta=int(displacement)-max_error;
        int q=(delta<0?-delta:delta)+2;
        q/=4;
        if(q>usable)q=usable;
        trim.units=delta<0?-q:q;
        prior=p.edge;
        local_start=reference;
        seen=true;
        ++next;
        return true;
    }
    bool ready(std::uint64_t epoch) {
        if(!seen || !epoch || next!=epoch+1)return fail(Risk::stale);
        return fault==Risk::none;
    }
};
}
