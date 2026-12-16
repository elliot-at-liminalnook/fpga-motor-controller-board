#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <stdexcept>
#include <type_traits>

namespace touch {
using std::abs;
using std::max;
using std::min;
using std::clamp;
static constexpr double tau = 6.28318530717958647692;
static constexpr double rad = tau/360., dt = .00005, fs = 2.e4;
static constexpr double codes = 1638.4, root3 = 1.7320508075688772935;
inline void require(bool flag, const char* reason) {
    if(!flag) throw std::invalid_argument(reason);
}
inline double sq(double x) { return x*x; }
inline bool whole(double x, double lo, double hi) {
    return x>=lo && x<=hi && x==std::floor(x);
}

#define FIELD(name, default_value) double name;
struct World {
#include "world.def"
};
struct Loop {
#include "loop.def"
};
struct Frame {
#include "input.def"
};
struct Trace {
#include "trace.def"
};
#undef FIELD

// A table contains one whole revolution without a duplicate endpoint.
struct Map {
    const double* y;
    int n;
    // Periodic four-point Lagrange interpolation in the physical model.
    // Keep ordinary linear interpolation in the implemented controller.
    double physical(double angle) const {
        double x = angle/tau;
        double p = (x-std::floor(x))*n;
        int j = min(int(p), n-1);
        double t = p-j;
        int a = j-1<0 ? n-1 : j-1;
        int b = j+1<n ? j+1 : 0;
        int c = b+1<n ? b+1 : 0;
        return ((2.-t)*(1.-t)*((1.+t)*y[j]*3.-t*y[a]) +
                t*(1.+t)*((2.-t)*y[b]*3.-(1.-t)*y[c]))/6.;
    }
    double operator()(double angle) const {
        double x = angle/tau;
        double p = (x-std::floor(x))*n;
        int j = min(int(p), n-1);
        return y[j] + (p-j)*(y[(j+1)%n]-y[j]);
    }
};

// Separate streams avoid changing the encoder errors when the number
// of current readings changes. Twelve centered draws have variance one.
struct Noise {
    uint32_t seed;
    explicit Noise(double key, uint32_t id) : seed(uint32_t(key) ^ id) {
        if(!seed) seed = 0x37bedc19u;
        for(int i=0;i<8;++i) uniform();
    }
    double uniform() {
        seed ^= seed<<13;
        seed ^= seed>>17;
        seed ^= seed<<5;
        return (double(seed)+.5)/4294967296.-.5;
    }
    double unit() {
        double a = 0.;
        for(int j=0;j<12;++j) a += uniform();
        return a;
    }
};

struct Vector {
    double a=0., b=0.;
    Vector operator+(Vector v) const { return {a+v.a,b+v.b}; }
    Vector operator-(Vector v) const { return {a-v.a,b-v.b}; }
    Vector operator*(double x) const { return {a*x,b*x}; }
    double dot(Vector v) const { return a*v.a+b*v.b; }
    double norm2() const { return dot(*this); }
    std::array<double,3> phases() const { return {a, .5*(root3*b-a), -.5*(root3*b+a)}; }
    static Vector axis(double rotor) { return {-std::sin(rotor), std::cos(rotor)}; }
    static Vector neutral(double u, double v, double w) {
        return {(2*u-v-w)/3.,(v-w)/root3};
    }
};

inline void check(const World& w, const Loop& c) {
    require(w.sample_phase>=0. && w.sample_phase<1. && (w.switched!=0. || w.sample_phase==.5),
            "sample phase");
    require(whole(w.seed,0.,4294967295.) && whole(w.refine,1,48), "seed or refinement");
    require(w.radius>0. && w.ratio>0. && w.inertia>0. && w.load_mass>=0.
         && w.viscous>=0. && w.pad>0. && w.dissipation>=0.
         && w.power>=.25 && w.power<=1., "mechanics");
    require(whole(w.contact_law,0,3) && (w.contact_law ?
            (w.indenter>0. && w.film>0. && w.elasticity>0. && !w.g1 && !w.g2 && !w.g3) :
            !(w.indenter || w.film || w.elasticity)),"coating parameters");
    require(w.under_mass>=0. && w.under_spring>=0. && w.under_dash>=0.
         && w.under_knee>=0. && w.under_stiff>=0. && w.under_visc>=0.
         && (w.under_mass ? (w.beam_k && w.face_mass && w.under_spring && !w.skin)
             : !(w.under_spring || w.under_dash || w.under_stiff || w.under_visc || w.under_knee)),
            "guided support");
    require(w.common_mass>=0. && (!w.common_mass || (w.beam_k &&
        sq(w.common_mass)<(w.under_mass ? w.under_mass : w.face_mass)*w.tip_mass)), "tip mass matrix");
    require(w.face_mass>=0. && w.face_dash>=0. && w.face_spring>=0.
         && w.face_knee>=0. && w.face_stiff>=0. && w.face_curve>=0.
         && w.face_web>=0. && w.face_span>=0. && ((w.face_web>0.)==(w.face_span>0.))
         && (!w.face_web || (w.face_mass>0. && !w.face_curve))
         && whole(w.face_grade,0,1) && (!w.face_grade || w.face_ramp>0.)
         && w.face_visc>=0. && w.face_ramp>=0. && (!(w.face_visc || w.face_ramp) || w.face_stiff>0.)
         && (w.face_mass ? (w.face_spring>0. && w.series>0.) :
             !(w.face_spring || w.face_knee || w.face_stiff || w.face_dash || w.face_curve)),
         "contact layer");
    require(w.pre>=0. && (w.pre==0. || w.dry>0.)
         && w.hard_share>=0. && w.hard_share<1. && (w.pre>0. || w.hard_share==0.),
         "pre-sliding resistance");
    require(w.series>=0. && w.curve>=0. && w.gap>=0. && w.transfer>=0. && w.progressive>=0.
         && w.knee>=0. && w.dry>=0. && w.output_dry>=0. && w.per_load>=0.
         && w.sliding>=0. && w.sliding<=1. && w.stribeck>=0. && whole(w.sense_link,0,1)
         && (w.series>0. ? w.load_mass>0. :
          !(w.sense_link || w.curve || w.gap || w.transfer || w.progressive || w.knee || w.extension || w.relative)),
         "transmission");
    require(w.bus>0. && whole(w.poles,1,100) && w.kt>0. && w.r>0.
         && w.feed>=0. && w.l>0. && w.dead>=0. && w.corner>0.
         && abs(w.ripple)<.8, "winding");
    require(whole(w.bits,4,24) && w.read_us>=0. && w.read_us<=5000.
         && w.rate>=500. && w.rate<=fs && w.sigma_deg>=0., "encoder");
    require(w.hyst_deg>=0. && w.hyst_deg<=90. && w.hyst_span>=0.
         && (!w.hyst_span || w.hyst_deg) && abs(w.angle_rho)<1.
         && abs(w.stray_per_A)<=1., "angle uncertainty");
    require(w.range_N>0. && w.signal_uV>0. && w.noise_uV>=0.
         && (!w.start_us || (w.start_us>=417. && w.start_us<50000.))
         && w.link_us>=0. && w.link_us<138. && w.tip_mass>=0.
         && w.tip_mass<=w.load_mass && w.lag_us>=0. && w.dither>=0., "acquisition");
    require(abs(w.gauge_shape)<=1. && w.gauge_radius>=.001 && w.gauge_radius<=.22
        && w.gauge_minor>=0. && w.gauge_minor<=1.
        && w.gauge_t1>=.0001 && w.gauge_t2>=w.gauge_t1
        && w.gauge_return>=.05 && w.gauge_return<=20.
        && w.converter_wave>0. && w.converter_wave<=200.,"bridge dynamics");
    require(c.cal_span>=0. && c.cal_span<=1.e4 && c.cal_gain>0. && c.cal_gain<=10.
        && (c.cal_span || !(c.cal_tare || c.cal_offset || c.cal_gain!=1. ||
        c.cal_a0 || c.cal_a1 || c.cal_a2 || c.cal_a3 || c.cal_b0 || c.cal_b1 || c.cal_b2 ||
        c.cal_d0 || c.cal_d1 || c.cal_d2 || c.cal_d3 || c.cal_r0 || c.cal_r1 || c.cal_r2 || c.cal_r3)),
        "bridge calibration");
    require(c.factor>0. && c.kt>0. && c.bus>0. && whole(c.poles,1,100)
         && c.cap>0. && c.span>c.cap && c.span<1000.
         && c.r>0. && c.l>0. && c.strength>0. && c.strength<=1., "current law");
    require(whole(c.samples,3,20) && 8400%(4*int(c.samples))==0
         && whole(c.advance,0,c.samples-1) && whole(c.carrier,1,10)
         && 4200%int(c.carrier)==0 && whole(c.drive,0,2), "timing");
    require((c.voltage==0. || (c.drive!=0. && c.voltage>=.5 && c.voltage<=2.))
         && whole(c.damper,0,4) && c.lead>=0. && c.rate_hz>0. && c.damping>=0. && c.kinematic>0.
         && c.bandwidth>=1. && c.bandwidth<=2000. && c.mass>0. && c.drag>=0.,
         "damping settings");
    require(whole(c.tracked,0,1) && (!c.tracked || c.damper==2. || c.damper==4.)
         && abs(c.aim)<=.01 && c.balance_fraction>=0. && c.balance_fraction<=1.,
         "map prediction");
    require(whole(c.command,0,3) && !(c.command==2. && c.damper==3.) && c.smoothing>=0. && whole(c.delay,0,128)
         && c.force_hz>0. && c.push>=0. && c.integrate>=0., "feedback");
    require(c.plan>=0. && c.plan<=2. && c.plan_hz>0. && c.plan_surface>=0.
         && c.plan_surface<=.02 && c.plan_face>=0. && c.plan_face<=2.
         && c.plan_stop>=0. && c.plan_ramp>=0. && c.plan_support>=0.
         && (!c.plan_support || (c.plan_web && c.plan_ramp && c.plan_stop))
         && whole(c.plan_grade,0,2) && (!c.plan_grade || c.plan_support)
         && c.plan_light>=0. && c.plan_light<=2. && c.plan_pause>=0.
         && c.plan_web>=0. && c.plan_linear>0.
         && c.plan_fit>=0. && c.plan_fit<=500. && c.plan_span>0.
         && c.plan_lag>=0. && c.plan_lag<=.005 && c.plan_release>=0.
         && c.plan_release<=2. && c.plan_slew>0. && c.plan_drag>=0. && c.plan_drag<=1.
         && (!c.plan || (c.command==3. && c.velocity_limit>0.)), "travel estimate");
    require(c.seek>=0. && c.retreat>=0. && c.clearance>=0. && c.return_hz>0.
         && c.seek_scale>0. && c.seek_hz>0. && c.seek_below>0.
         && (!(c.seek || c.retreat) || (c.command==3. && c.damper==4.
             && c.velocity_limit>=max(c.seek,c.retreat) && c.anchor>0.)),
         "approach settings");
    require(w.beam_k || !(w.lateral0 || w.lateral1 || w.lateral2 || w.lateral3 ||
        w.lateral4 || w.lateral5 || w.lateral6 || w.compliance0 || w.compliance1 ||
        w.compliance2 || w.compliance3 || w.compliance4 || w.compliance5 ||
        w.stroke0 || w.stroke1 || w.stroke2 || w.stroke3 || w.along0 || w.along1
        || w.along2 || w.along3 || w.along4 || w.along5),"lateral terms without a beam");
    require(w.beam_k>=0. && w.beam_b>=0. && w.beam_read_b>=0. && w.beam_read_b<=1.
         && ((!w.beam_k && !w.beam_b && !w.beam_read_b) ||
             (w.beam_k && w.face_mass && w.series>0. && w.tip_mass>0. &&
              w.tip_mass<w.load_mass && !w.sense_link && !w.opposed_tip && !w.guide_read)),
          "instrument beam and moving masses");
    require(w.guide_k>=0. && w.guide_b>=0. && w.guide_read>=0. && w.guide_read<=1.
         && (!(w.guide_k || w.guide_b || w.guide_read) || w.series>0.),"output guide");
    require(w.opposed>=0. && w.opposed<=1.5*w.load_mass && w.opposed_tip>=0.
         && w.opposed_tip<=w.opposed && w.opposed_tip<=1.5*w.tip_mass
         && w.counter_arm>=0. && w.counter_arm<=6.
         && abs(w.counter_dx)<=.2 && abs(w.counter_dy)<=.2
         && (!w.opposed || (w.counter_arm>0. && w.series>0.
             && w.opposed*w.counter_arm/(1.+w.counter_arm)<=w.load_mass
             && w.opposed_tip*w.counter_arm/(1.+w.counter_arm)<=w.tip_mass)),
          "opposed load");
    require(c.time_lead>=0. && c.time_lead<=.01 && c.base_hz>=2. && c.base_hz<=1000.,
         "acceleration lead");
    require(abs(c.trim_mass)<=.2 && abs(c.carry_mass)<=.2
        && (!c.carry_mass || c.command==3.)
        && c.sag>=0. && c.sag<=2. && c.sag_speed>0. && c.sag_speed<=.05
        && c.sag_k>0. && c.sag_curve>=0. && c.sag_hz>0. && c.trim_hz>0.
        && (!c.sag || (c.command==3. && c.carry_mass && c.plan && c.sag_speed<=c.velocity_limit)),
            "motion compensation");
    require(c.droop>=0. && c.droop<=1. && c.resist>=1. && c.resist<=3.
         && c.current_corner>0. && c.current_corner<=100.
         && (!c.droop || (c.rate_share>0. && c.drive!=0. && c.voltage==0.)),
            "current damping");
    require((!c.hold_i && !c.hold_p && !c.hold_b) ||
            (c.hold_i>0. && c.hold_p>=0. && c.hold_b>0. && c.rate_share>0.),
            "firm hold gains");
    require(c.rate_share>=0. && c.rate_share<=1. && c.rate_stroke>=0. && c.rate_stroke<=1.
         && c.rate_limit>=0. && c.rate_creep>=0.
         && (!c.rate_creep || c.follow_gate==1. || c.follow_gate==3.)
         && c.rate_min>0. && c.rate_motion>0. && c.rate_scale>0. && c.rate_cutoff>0.
         && c.rate_slew>0. && c.rate_max>0.
         && (!c.rate_share || (c.command==3. && c.plan && c.damper==4.)),
            "contact damping");
    require(whole(c.follow_gate,0,3) && c.follow_motion>=0. && c.follow_time>0.
         && c.follow_compliance>0. && c.follow_compliance<=2.
         && (!c.follow_gate || (c.follow_hz && c.plan && c.plan_pause>0.))
         && (!(c.follow_gate==1 || c.follow_gate==3) || c.follow_motion>0.),
         "motion gate settings");
    require(c.follow_hz>=0. && c.follow_above>=0. && c.follow_speed>0.
         && c.follow_share>=0. && c.follow_share<=1. && (!c.follow_hz || c.command==3.),
         "follower settings");
    require(c.boost>=0. && c.boost_below>=0. && c.boost_hz>0. && c.boost_error>0. && whole(c.soften,0,1)
         && ((!c.boost && !c.soften) || c.command==3.),"slow correction settings");
    require(c.portion>=0. && c.portion<=1. && c.velocity_limit>=0. && c.effort_limit>=0.
         && (c.command==3. ? (c.damper==4. && c.anchor>0. && c.integrate>0.) :
             (!c.anchor && !c.velocity_limit && !c.effort_limit)), "anchor settings");
}
} // namespace touch
