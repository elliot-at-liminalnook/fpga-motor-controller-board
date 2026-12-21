// Independent winding in three real currents, shunt response, timing and mean.
#include "../lab/transducer.hpp"
#include "../controller/current.h"
#include <cassert>
#include <cstdio>
#include <random>
namespace {
using namespace switched;
struct State {
    double i=0.,filter=0.,amp=0.,q=0.,u=0.,p=0.,in=0.;
    State operator+(State b) const {
        return {i+b.i,filter+b.filter,amp+b.amp,q+b.q,u+b.u,p+b.p,in+b.in};
    }
    State operator*(double d) const {return {i*d,filter*d,amp*d,q*d,u*d,p*d,in*d};}
};
int test() {
    std::mt19937 rng(393939);
    double error=0.,energy=0.,endpoint=0.,transducer=0.;
    auto uniform=[&]() {return double(rng())/4294967296.;};
    for(int trial=0;trial<120;++trial) {
        Motor m={.029+uniform()*.015,(7+uniform()*18)*1e-6,.08,12.};
        double V=29+18*uniform(), speed=-200+400*uniform(), t0=uniform()*6.283;
        double T=50.e-6/(1+trial%5), w=speed*m.pairs;
        C initial={80*uniform()-40,80*uniform()-40};
        Winding motor(m,speed,t0,initial);
        Work result;
        State truth[3];
        Receiver amp[3];
        const Analog part={.65e-6,1.1e-6,160.e-9};
        for(int k=0;k<3;++k) {
            double angle=2*std::numbers::pi*k/3;
            double x=initial.real()*std::cos(angle)+initial.imag()*std::sin(angle);
            truth[k]={x,x,x};
            amp[k].prepare(part,m.R/m.L,w);
            amp[k].first=x; amp[k].second=x;
        }
        float widths[3];
        std::array<double,8> edge={0.,1.};
        for(int k=0;k<3;++k) {
            widths[k]=float(.08+.84*uniform());
            edge[2+k]=.5-.5*widths[k]; edge[5+k]=.5+.5*widths[k];
        }
        std::sort(edge.begin(),edge.end());
        for(int n=0;n<7;++n) {
            Phases pole{};
            for(int k=0;k<3;++k) pole[k]=std::abs(edge[n+1]+edge[n]-1.)<widths[k]?V:0.;
            auto s=motor.make(pole);
            double t=(edge[n+1]-edge[n])*T;
            motor.advance(s,t,result);
            for(int k=0;k<3;++k) {
                Segment seg(amp[k],s,k);
                seg.advance(amp[k],t,rot(w*t),std::exp(-t*m.R/m.L));
                const double v=pole[k]-(pole[0]+pole[1]+pole[2])/3.;
                const int count=1+int(t/5e-9);
                double h=t/count;
                auto rate=[&](double time,State x) {
                    double angle=t0-2*std::numbers::pi*k/3+time*w;
                    double c=std::cos(angle),sn=std::sin(angle);
                    double di=(v-m.R*x.i-speed*m.K*c/1.5)/m.L;
                    return State{di,(x.i+part.lead*di-x.filter)/part.filter,
                        (x.filter-x.amp)/part.amplifier,c*x.i/1.5,-sn*x.i/1.5,
                        m.R*x.i*x.i,v*x.i};
                };
                State &x=truth[k];
                for(int step=0;step<count;++step) {
                    double ts=edge[n]*T+step*h;
                    State a=rate(ts,x), b=rate(ts+.5*h,x+a*(.5*h));
                    State c=rate(ts+.5*h,x+b*(.5*h)), d=rate(ts+h,x+c*h);
                    x=x+(a+b*2+c*2+d)*(h/6);
                }
                transducer=std::max({transducer,std::abs(x.filter-amp[k].first),
                                     std::abs(x.amp-amp[k].second)});
                error=std::max(error,std::abs(x.i-phase(motor.current)[k]));
            }
        }
        State sum=truth[0]+truth[1]+truth[2];
        energy=std::max({energy,std::abs(sum.p-result.copper_J),
                        std::abs(sum.in-result.electrical_J),std::abs(result.balance())});
        C mean=result.amp_s/T;
        error=std::max(error,std::abs(C(sum.q,sum.u)/T-mean));
        EPair estimate;
        auto xy=[](C v) {return e_xy(float(v.real()),float(v.imag()));};
        assert(e_endpoints(xy(initial),xy(motor.current),xy(rot(t0+.5*w*T)),widths,
                            float(m.R*T/m.L),float(w*T),float(T*V/m.L),&estimate));
        endpoint=std::max(endpoint,std::abs(C(estimate.x,estimate.y)-mean));
    }
    std::printf("120 RK4 comparisons, worst differences %.4g A winding, %.4g A amplifier, %.4g J, %.4g A observer\n",
            error,transducer,energy,endpoint);
    assert(error<1e-8 && energy<1e-10 && transducer<1e-6 && endpoint<.0003);
    return 0;
}
}
int main() {return test();}
