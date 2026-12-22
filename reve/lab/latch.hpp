#pragma once
/* Observation only. Compute partial intervals on a copy without adding events
   to the time grid driving the normal controller or disturbing the ADC. */
namespace interrupt {
using namespace rotation;
using rotation::Interval;
using rotation::Winding;
struct Tap {
    double *data=nullptr;
    int size=0;
    const double *fractions=nullptr;
    void take(const Winding &start,const Interval &sofar,const Phases &volts,
              double now,double width,const Point *ref,double base,int &next,
              bool in_transition) const {
        if(!data)return;
        constexpr double period=tick/3.;
        while(next<size && fractions[next]*period<=now+width+1.e-15) {
            double elapsed=std::clamp(fractions[next]*period-now,0.,width);
            Winding copy=start;
            Interval part=sofar;
            copy.step(elapsed,at(ref,base+now+.5*elapsed),volts,part);
            auto f=at(ref,base+now+elapsed);
            auto state=copy.state;
            auto axis=C(f.x,f.y);
            C g=C(f.A,f.B);
            auto point=state*axis;
            double torque=1.5*(dot(point,g)+copy.pair*(copy.Lq-copy.Lu)*state.real()*state.imag());
            double *row=data+((evidence::port.done-1)*size+next)*17;
            double values[17]={state.real(),state.imag(),f.x,f.y,f.A,f.B,f.speed,
                std::max(part.peak_A,top(point)),part.Nm_s,part.time,torque,copy.field(),copy.R,
                volts[0],volts[1],volts[2],double(in_transition)};
            std::copy(values,values+17,row);
            ++next;
        }
    }
};
static thread_local Tap tap;
extern "C" void sample_cut(double *out,int n,const double *points) {
    tap={out,n,points};
}
}
