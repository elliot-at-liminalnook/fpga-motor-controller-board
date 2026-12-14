#include "../plant/motor.hpp"
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace drive;
#define CHECK(condition) do { if (!(condition)) {std::fprintf(stderr,"line %d failed %s\n",__LINE__,#condition);std::exit(1);} } while(0)

constexpr double h=1./36e6;
static double locked() {
    Motor m;
    m.p.check();
    m.p.mode=Spec::CLAMP;
    double r=m.p.R+m.p.shunt_R+m.p.switch_R;
    double largest=0;
    for(int k=1;k<=72000;k++) {
        m.step(8+2+4,3.,0.,h);
        double exact=2.*(1.-std::exp(-r*h*k/m.p.L))/r;
        largest=std::max(largest,std::abs(m.i[0]-exact));
        CHECK(std::abs(m.i[1]+.5*exact)<1e-7 && std::abs(m.i[2]+.5*exact)<1e-7);
    }
    CHECK(largest<1e-7 && m.kcl<1e-10);
    CHECK(std::abs(m.balance())<1e-10);
    return largest;
}
static double shorted() {
    Motor m;
    m.p.mode=Spec::DYNO;
    m.joint.w=4.9;
    double initial=m.kinetic();
    double r=m.p.R+m.p.shunt_R+m.p.switch_R;
    double x=m.omega()*m.p.poles*m.p.L;
    double emf=m.omega()*(2./3.)*m.p.Kt;
    double iq=-emf*r/(r*r+x*x);
    double id=iq*x/r;
    for(int k=0;k<360000;k++) m.step(7,48.,0.,h);
    double diff=std::hypot(m.iq-iq,m.id-id);
    CHECK(diff<1.e-6 && !m.e.dc && m.e.external<0.);
    CHECK(std::abs(m.balance(initial))<1.e-8);
    return diff;
}
static double coast() {
    Motor m;
    m.joint.w=1.;
    for(int k=0;k<3600;k++) m.step(0,48.,0.,h);
    CHECK(m.iq==0. && m.id==0. && m.joint.w==1.);
    m.p.mode=Spec::CLAMP; m.joint.w=0.;
    m.i={24., -12., -12.};
    double initial=m.field();
    for(int k=0;k<3600;k++) m.step(0,48.,0.,h);
    CHECK(maxabs(m.i)==0 && m.e.dc<0 && m.e.diode>0);
    CHECK(std::abs(m.balance(initial))<1.e-10);
    CHECK(std::abs(m.e.floating)/initial<1.e-4);
    CHECK(-m.e.dc<initial && -m.e.dc>.8*initial);
    // A fast enough shaft can still charge the supply with all gates off.
    Motor g;
    g.p.mode=Spec::DYNO; g.joint.w=90.;
    for(int k=0;k<18000;k++) g.step(0,48.,0.,h);
    CHECK(g.e.dc<-.001 && g.e.external<0.);
    return -m.e.dc/initial;
}
static void all_states() {
    int combinations=0;
    for(unsigned g=0;g<64;g++) {
        Motor m;
        if (g&(g>>3)) {
            try { m.step(g,48.,0.,h); CHECK(false); }
            catch(const std::domain_error&) {}
            continue;
        }
        ++combinations;
        for(int k=0;k<40;k++) {
            m.i={k-19.,2.*k-46.,65.-3.*k};
            m.joint.w=k*2.-40.; m.joint.q=k*.01;
            m.step(g,36.+.2*k,0.,h);
            CHECK(m.kcl<1.e-10);
            for(int j=0;j<3;j++) {
                if (g&(9<<j)) continue;
                CHECK(m.terminal[j]>-1.5 && m.terminal[j]<36.+.2*k+1.5);
                if (m.i[j]>0.) CHECK(m.terminal[j]<=0.);
                if (m.i[j]<0.) CHECK(m.terminal[j]>=36.+.2*k);
            }
        }
    }
    CHECK(combinations==27);
}
static Motor drive_test(int ratio,double capacitance=0.) {
    Motor m;
    m.p.inertia=.02;
    m.p.pole_C=capacitance;
    m.p.viscous=.004;
    for(int k=0;k<108000*ratio;k++) {
        // Alternating two active states and two zero states, with open intervals.
        int b=(k/ratio)%1800;
        unsigned g=b<800?7:b<819?0:b<900?8+16+4:b<960?16+1+4:b<985?0:56;
        m.step(g,24.,.02,h/ratio);
    }
    return m;
}
int main() {
    auto r=locked(), s=shorted(), f=coast();
    all_states();
    Motor a=drive_test(1), b=drive_test(2), c=drive_test(4);
    double err=std::abs(a.balance())/std::abs(a.e.dc);
    double dq=std::hypot(a.iq-c.iq,a.id-c.id);
    CHECK(a.joint.q>0 && a.joint.w>0 && a.e.gear>0);
    CHECK(err<.0002 && dq<.01);
    CHECK(std::abs(c.balance())<std::abs(b.balance()) && std::abs(b.balance())<std::abs(a.balance()));
    std::printf("{\"RL_max_error_A\":%.6g,\"short_circuit_error_A\":%.6g,"
        "\"coast_recovery_fraction\":%.7g,\"gate_states\":27,\"shoot_through_rejected\":37,"
        "\"step_1_4_delta_A\":%.6g,\"relative_balance\":[%.6g,%.6g,%.6g],"
        "\"position_rad\":%.6g,\"speed_rad_s\":%.6g,\"KCL_A\":%.6g}\n",
        r,s,f,dq,err,std::abs(b.balance()/b.e.dc),std::abs(c.balance()/c.e.dc),a.joint.q,a.joint.w,a.kcl);
}
