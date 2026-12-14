#include "../plant/motor.hpp"
#include <cmath>
#include <cstdio>
#include <cstdlib>
using namespace drive;
#define CHECK(condition) do{if (!(condition)) {std::fprintf(stderr,"charge line %d failed %s\n",__LINE__,#condition);std::exit(1);}}while(0)
constexpr double step=1./36e6,C=6.296723040830648e-9;

double ring(int n) {
    // Series RLC under the zero-sum mode with no diode conduction.
    Motor m;
    m.p.mode=Spec::CLAMP; m.p.pole_C=C;
    m.caps.v={24,24,24};
    m.i={.2,-.1,-.1};
    double initial=m.field();
    double alpha=.5*(m.p.R+m.p.shunt_R)/m.p.L;
    double w=std::sqrt(1/(C*m.p.L)-alpha*alpha);
    double max_error=0;
    for(int k=0;k<72*n;k++) {
        m.step(0,48.,0.,step/n);
        double t=(k+1)*step/n;
        double ref=.2*std::exp(-alpha*t)*(std::cos(w*t)-alpha*std::sin(w*t)/w);
        max_error=std::max(max_error,std::abs(m.i[0]-ref));
    }
    CHECK(std::abs(m.balance(initial))<1.e-15 && m.e.diode==0 && m.e.dc==0.);
    return max_error;
}
double work() {
    // A ramp into each clamp, also checking its transition to and from
    // the region where the diode is off. Check charge and work separately.
    double worst=0.;
    for(double start:{-.8,0.,20.,47.8,48.8})
        for(int n=-1000;n<=1000;n++) {
            ChargeLeg leg{n*100.,1000.,start,48.,.8,C/step,0};
            auto b=leg.evaluate(0.);
            double current=b.rail-(b.end-start)*C/step;
            CHECK(std::abs(current-b.M)<1.e-11);
            CHECK(std::abs(b.M*leg.Z-b.mean-leg.d)<1.e-9);
            if (b.rail>0.) CHECK(!b.high && b.end==-.8);
            if (b.rail<0.) CHECK(b.high && b.end==48.8);
            double delta=(b.end*b.end-start*start)*.5*C;
            double from=b.high?48.*b.rail*step:0.;
            double loss=.8*std::abs(b.rail)*step;
            worst=std::max(worst,std::abs(from-loss-delta-b.mean*b.M*step));
        }
    return worst;
}
Motor forcing(int n) {
    Motor m;
    m.p.pole_C=C;
    m.p.mode=Spec::CLAMP;
    for(unsigned j=0;j<86400u*n;j++) {
        // Exercise asynchronous switch releases and clamping at each rail.
        unsigned b=(j/n)%1800;
        unsigned g=b<390?7:b<448?0:b<491?14:b<1270?56:b<1330?0:b<1370?21:7;
        m.step(g,48.,0.,step/n);
    }
    CHECK(m.e.dc>0. && m.e.diode>0. && m.e.charge>0.);
    CHECK(std::abs(m.balance())/(m.e.dc)<1.e-9);
    CHECK(m.kcl<1.e-10);
    return m;
}
double falling_bus() {
    // All three open poles were at the old upper clamp. A uniform drop
    // cannot produce differential motor current. All excess charge goes
    // to the bus and no extra energy is available to the neutral.
    Motor m;
    m.p.mode=Spec::CLAMP; m.p.pole_C=C;
    m.caps.v={48.8,48.8,48.8};
    double before=m.field();
    m.step(0,28.,0.,step);
    double q=3.*C*20.;
    CHECK(maxabs(m.i)<1e-11 && m.kcl<1e-12);
    CHECK(std::abs(m.e.dc+28.*q)<1.e-16);
    CHECK(std::abs(m.e.diode-.8*q)<1.e-16);
    CHECK(std::abs(m.e.charge-10.*q)<1.e-16);
    CHECK(std::abs(m.balance(before))<1.e-16);
    // Repeated falling and rising rails, including poles that change
    // conduction state during the same step.
    for(int k=0;k<20000;++k) {
        int j=k%1800;
        auto gates=j<494?7:j<520?0:j<734?14:j<800?0:j<1580?56:0;
        m.step(gates,29.+4.*std::sin(k*.05),0.,step);
    }
    CHECK(m.kcl<1e-10 && std::abs(m.balance(before))<1e-10);
    return m.kcl;
}
int main(){
    auto a=ring(1),b=ring(2),c=ring(4);
    CHECK(a<.001 && b<.27*a && c<.27*b);
    double bus_error=falling_bus();
    double err=work(); CHECK(err<1.e-16);
    auto x=forcing(1),y=forcing(2),z=forcing(4);
    double diff=std::abs(x.iq-z.iq);
    CHECK(diff<.01 && std::abs(y.iq-z.iq)<.5*diff);
    std::printf("{\"free_ring_error_A\":[%.6g,%.6g,%.6g],\"clamp_points\":10005,"
                "\"worst_step_energy_J\":%.6g,\"forced_balance_J\":%.6g,"
                "\"forced_delta_A\":%.6g,\"forced_current_A\":%.6g,"
                "\"loss_J\":%.6g,\"iterations\":%u,\"rail_kcl_A\":%.6g}\n",a,b,c,err,std::abs(x.balance()),
                diff,x.iq,x.e.total_losses(),x.caps.iterations,bus_error);
}
