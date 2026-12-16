#pragma once
#include "base.hpp"
#include "strain.hpp"
#include "receiver.hpp"
#include "../../plant/loadcell.hpp"

namespace touch {
struct Encoder {
    Noise noise;
    const World& w;
    std::array<double,104> history{};
    unsigned next = 0;
    double previous_time = -1.e9;
    bool delivered=false;
    double reading = 0.;
    double magnetic = 0., prior = 0., jitter = 0., current_error = 0.;
    double advance(double a,double phase_u) {
        double x=a;
        if(w.stray_per_A!=0.) {
            double ratio=w.stray_per_A*phase_u;
            // Superposition in the plane of rotation, relative to the
            // mounted magnet. Coupling is a separate fault assumption.
            double d=w.stray_direction-a;
            double r=1.+ratio*std::cos(d), s=ratio*std::sin(d);
            require(sq(r)+sq(s)>.25,"inadequate angle field");
            x+=std::atan2(s,r);
        }
        if(w.hyst_deg>0.) {
            const double e=.5*w.hyst_deg*rad;
            const double dx=x-prior;
            if(next) {
                if(!w.hyst_span) magnetic=clamp(magnetic-dx,-e,e);
                else if(dx!=0.) {
                    const double branch=-std::copysign(e,dx);
                    magnetic+=-std::expm1(-abs(dx)/(rad*w.hyst_span))*(branch-magnetic);
                }
            }
            prior=x;
            x+=magnetic;
        }
        current_error=x-a;
        return x;
    }
    explicit Encoder(const World& world)
        : noise(world.seed,0xf321a87du), w(world) {
        for(int j=0;j<104;++j) history[103-j] =
            w.theta+w.ratio/w.radius*(w.x0-dt*(1+j)*w.v0);
    }

    // Acquisition at the specified rate with a constant propagation delay.
    // The controller sees only the newest completed conversion.
    double read(int k, double angle,double phase_u=0.) {
        history[next%104] = advance(angle,phase_u);
        double now = k*dt;
        double available = std::floor(now*w.rate+1.e-10)/w.rate;
        delivered=available>previous_time;
        if(delivered) {
            double ago = max(0.,(now-available+w.read_us*1.e-6)/dt);
            int age = int(ago);
            require(age+1<104, "encoder history overflow");
            double x = history[(next+104-age)%104];
            x += (ago-age)*(history[(next+103-age)%104]-x);
            double white=noise.unit();
            if(next && w.angle_rho)
                jitter=w.angle_rho*jitter+std::sqrt(1.-sq(w.angle_rho))*white;
            else jitter=white;
            double error = rad*(w.angle_bias+w.shape_deg*std::sin(2*x+.45)
                           +w.third_deg*std::sin(3*x-.31)+w.sigma_deg*jitter);
            double step = tau/std::ldexp(1.,int(w.bits));
            reading = std::nearbyint((x+error)/step)*step;
            previous_time = available;
        }
        ++next;
        return reading;
    }
};

struct CurrentSense {
    const World& w;
    const Loop& c;
    Noise noise;
    Receiver receiver;
    Vector filtered{};
    double lag;
    std::array<std::array<unsigned short,5>,40> codes_buffer{};
    unsigned next=0;
    CurrentSense(const World& world, const Loop& loop, Vector start, double h)
        : w(world), c(loop), noise(w.seed,0x3319ac78u), receiver(w,start), filtered(start),
          lag(w.lag_us>0. ? std::exp(-h/(w.lag_us*1.e-6)) : 0.) {
        for(int j=0;j<40;++j) sample(start);
        receiver.begin();
    }

    void sample(Vector amps) {
        auto phases = amps.phases();
        auto& row = codes_buffer[next++%40];
        for(int j=0;j<5;++j) {
            double factor=j<3 ? w.adc_gain : w.witness_gain;
            double shift=j==0 ? w.offset : 0.;
            double scaled=phases[j%3]*factor+shift+w.common_A;
            double code=w.inline_adc ? receiver.code(j,factor,shift+w.common_A)
                                     : scaled*(codes/c.span)+2048.;
            code+=w.dither*2.*noise.uniform();
            row[j] = static_cast<unsigned short>(std::round(clamp(code,0.,4095.)));
        }
    }

    // Exact step response at the end of a subinterval to its midpoint value.
    void clock(Vector average, Vector endpoint, int step) {
        Vector mid = average;
        if(w.lag_us>0.) {
            mid = average + (filtered-average)*std::sqrt(lag);
            filtered = average+(filtered-average)*lag;
        }
        if(2*step+1==int(w.refine)) sample(mid);
        if(2*step+2==int(w.refine)) sample(w.lag_us>0. ? filtered : endpoint);
    }

    void follow(Vector start, Vector end, double interval) {
        // Exact filtered endpoint for a linear current ramp in a gate state.
        if(w.lag_us==0.) {
            filtered=end;
            return;
        }
        double z=interval/(w.lag_us*1.e-6);
        double a=-std::expm1(-z);
        double b=z<1.e-5 ? z*(.5-z/6.) : 1.-a/z;
        filtered=filtered+(start-filtered)*a+(end-start)*b;
    }

    template<class In>
    void take(In& out) const {
        unsigned start = next - unsigned(c.samples+c.advance);
        for(unsigned j=0;j<unsigned(c.samples);++j) {
            auto& row = codes_buffer[(start+j)%40];
            for(int k=0;k<5;++k) out.raw[j][k] = row[k];
        }
    }
};

struct PadSense {
    const World& w;
    strain::Filter filter;
    BridgeMaterial material;
    Noise noise;
    const unsigned denominator;
    int64_t acc=0;
    int discard=0;
    double value=0., pending=0., arrival=1.e10;
    int samples=0;
    bool overload=false;

    PadSense(const World& world, const Loop& c)
        : w(world), material(w,dt/(c.samples*w.refine)), noise(w.seed,0x7e27a8c5u),
          denominator(unsigned(fs*c.samples*w.refine)) {
        if(w.start_us) {
            // 380 input periods fill the two stages. The first
            // aligned settled value is at 384 ticks. Center that
            // conversion on the specified readiness time and keep
            // the 128-tick output cadence thereafter.
            static_assert(strain::Filter::width==380);
            discard=2;
            acc=-std::llround((w.start_us*.9216-384.)*denominator);
        }
    }

    void clock(double end, double h, double force, double disturbance, double temperature=0.) {
        // Physical overload is retained separately from front-end clipping.
        overload |= abs(force)>w.range_N;
        double x = w.gain*material.sense(force,temperature)+w.zero+disturbance;
        acc+=921600;
        while(acc>=denominator) {
            acc-=denominator;
            double t = end-h*acc/921600.;
            deliver(t);
            double out;
            if(filter.push(x,out)) {
                if(discard) {--discard; continue;}
                double uV = out*w.signal_uV/w.range_N+w.noise_uV*noise.unit();
                if(w.converter_curve) uV+=w.converter_curve*
                    std::sin(w.converter_phase+tau*w.converter_wave*out*w.signal_uV/(78125.*w.range_N));
                overload |= abs(uV)>34375.;
                double lsb = 5.e6/(128.*8388608.);
                pending = std::nearbyint(clamp(uV,-34375.,34375.)/lsb)*lsb
                         *w.range_N/w.signal_uV;
                arrival = t+w.link_us*1.e-6;
            }
        }
        deliver(end);
    }
    void deliver(double now) {
        if(arrival<=now+1.e-14) {
            ++samples;
            value = pending;
            arrival = 1.e10;
        }
    }
};
} // namespace touch
