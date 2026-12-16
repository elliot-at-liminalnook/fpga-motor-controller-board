#pragma once
#include "base.hpp"
#include <complex>

namespace touch {
// A narrow-band adaptive feedforward. Each cycle fits a sine and cosine
// to command and observation, then revises a bounded local contribution
// for the next cycle. There is no access to force truth or a future input.
struct Repeat {
    using Pair=std::complex<double>;
    const Loop& c;
    int period=0, tick=0, cycle=0;
    double step=0.,last=0.,lead=0.,amplitude=0.,applied=0.;
    Pair align=1., command{}, observed{}, driven{}, prior{}, next{}, inverse{};
    bool blocked=false;

    explicit Repeat(const Loop& policy): c(policy) {
        if(!c.period) return;
        require(whole(c.period,100,4000) && c.period_gain>0. && c.period_gain<=1.
            && abs(c.period_lead)<=180. && c.period_delay>=0. && c.period_delay<=.002
            && c.period_bound>0. && c.period_bound<=.2 && c.period_guard>=c.period_bound
            && c.period_guard<=.5 && c.period_auto>=0. && c.period_auto<=1.,"periodic policy");
        period=int(c.period);
        step=tau/period;
        align=std::polar(1.,step*c.period_delay*fs);
        lead=c.period_lead;
        inverse=std::polar(1.,rad*lead);
    }

    void clear() {
        blocked=false;
        tick=cycle=0;
        amplitude=applied=last=0.;
        command=observed=driven=prior=next=Pair{};
        lead=c.period_lead;
        inverse=std::polar(1.,rad*lead);
    }

    void finish() {
        const double scale=2./period;
        Pair output=scale*observed*align;
        Pair requested=scale*command;
        Pair effective=scale*driven;
        Pair error=requested-output;
        amplitude=std::abs(error);
        prior=next;
        // The first cycle includes the onset. Require another cycle
        // before allowing any update to the local target.
        if(cycle) {
            if(c.period_auto && std::abs(effective)>.004 && std::abs(output)>.003) {
                Pair r=effective/output;
                Pair estimate=r*clamp(std::abs(r),.45,1.65)/std::abs(r);
                inverse+=c.period_auto*(estimate-inverse);
                lead=std::arg(inverse)/rad;
            }
            next+=c.period_gain*error*inverse;
            if(std::abs(next)>c.period_bound) next*=c.period_bound/std::abs(next);
        }
        command=observed=driven=Pair{};
        tick=0;
        ++cycle;
    }

    double adjust(double enabled,double request,double sensor,bool valid) {
        require(whole(enabled,0,1) && (!enabled || period),"periodic command");
        if(!enabled) {
            if(blocked || tick || cycle) clear();
            return 0.;
        }
        if(!valid || request<=c.period_guard || abs(sensor-request)>c.period_guard ||
           ((tick || cycle) && abs(request-last)>c.period_bound)) blocked=true;
        last=request;
        if(blocked) return applied=0.;
        if(tick==period) finish();
        double phi=step*(tick+.5);
        Pair wave(std::sin(phi),std::cos(phi));
        // Crossfade for a whole period, including across phase wraps.
        double share=.5-.5*std::cos(phi*.5);
        Pair fitted=prior+share*(next-prior);
        applied=(std::conj(wave)*fitted).real();
        command+=request*wave;
        observed+=sensor*wave;
        driven+=(request+applied)*wave;
        ++tick;
        return applied;
    }
};
} // namespace touch
