// Independent orbit check. Real three-wire currents, no frequency-domain
// assumptions or controller plant helpers. No machine or board interface.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <numbers>
#include <stdexcept>

namespace {
constexpr double tau=2*std::numbers::pi;
struct Three {
    double x,y,z;
    double norm() const { return x*x+y*y+z*z; }
    double top() const {return std::max({std::abs(x),std::abs(y),std::abs(z)});}
    Three operator+(const Three &b) const { return {x+b.x,y+b.y,z+b.z}; }
    Three operator*(double a) const { return {x*a,y*a,z*a}; }
    double dot(const Three &b) const {return x*b.x+y*b.y+z*b.z;}
};
struct Pair {Three axis,slope;};
inline Pair basis(double theta) {
    const double c=std::cos(theta),s=std::sin(theta),r=std::sqrt(.75);
    return {{c,-.5*c+r*s,-.5*c-r*s},{-s,.5*s+r*c,.5*s-r*c}};
}
struct Input {
    double voltage,rate,resistance,inductance,constant,mechanical,request;
    int pairs,angles,steps;
};
struct Result {
    double commanded=0,mean=0,mean_square=0,phase_square=0,peak=0;
    double zero_sample=0,mid_sample=0,residual=0,net_power=0;
};
void require(bool okay) {
    if(!okay) throw std::invalid_argument("Check independent trajectory");
}
void resolve(const Input& p,Result& out) {
    const double T=1/p.rate;
    const double e=p.constant*p.mechanical/1.5;
    const double w=p.mechanical*p.pairs;
    const int history=1+int(29*p.inductance/(T*p.resistance));
    const double r=p.resistance, L=p.inductance;
    require(p.voltage>0 && p.rate>0 && r>0 && L>0 && p.steps>=1 && p.angles>0 &&
            history<40000 && w*T<1. && p.request>=0);
    // Repeat from zero at a grid of orientations unrelated to the old Fourier bins.
    for(int j=0;j<p.angles;++j) {
        const double finish=tau*(j+.236)/p.angles;
        Three i{};
        for(int k=-history;k<=0;++k) {
            bool score=k==0;
            double angle=finish+(k-.5)*w*T;
            auto [q,sl]=basis(angle+.5*w*T);
            Three v=q*(e+r*p.request)+sl*(w*L*p.request);
            double center=.5*(std::max({v.x,v.y,v.z})+std::min({v.x,v.y,v.z}));
            Three d=(v+Three{-center,-center,-center})*(1/p.voltage)+Three{.5,.5,.5};
            std::array<double,9> edge={0.,.5,1.,.5-.5*d.x,.5+.5*d.x,
                                      .5-.5*d.y,.5+.5*d.y,.5-.5*d.z,.5+.5*d.z};
            std::sort(edge.begin(),edge.end());
            require(edge.front()==0. && edge.back()==1.);
            for(int n=0;n<8;++n) {
                double a=edge[n], b=edge[n+1];
                if(b-a<1e-15)continue;
                double t=std::abs(b+a-1.);
                Three supply{double(t<d.x),double(t<d.y),double(t<d.z)};
                double neutral=(supply.x+supply.y+supply.z)/3.;
                Three voltage=(supply+Three{-neutral,-neutral,-neutral})*p.voltage;
                if(score && (a==0 || a==.5)) {
                    auto current=i.dot(basis(angle+w*T*a).axis)/1.5;
                    (a==0 ? out.zero_sample:out.mid_sample)+=current;
                }
                const int count=1+int((b-a)*p.steps);
                double frac=(b-a)/count;
                const double h=T*frac;
                for(int step=0;step<count;++step) {
                    double start=angle+w*T*(a+step*frac);
                    const auto axis0=basis(start).axis;
                    const auto axism=basis(start+.5*h*w).axis;
                    const auto axis1=basis(start+h*w).axis;
                    auto delta=[&](Three x,Three rotor){
                        return (voltage+rotor*(-e)+x*(-r))*(h/L);
                    };
                    // Classical fourth order integration split at each switch edge.
                    auto di1=delta(i,axis0);
                    auto i2=i+di1*.5,di2=delta(i2,axism);
                    auto i3=i+di2*.5,di3=delta(i3,axism);
                    auto i4=i+di3,di4=delta(i4,axis1);
                    auto increment=(di1+di2*2+di3*2+di4)*(1./6);
                    if(score) {
                        double a0=i.dot(axis0)/1.5, a2=i2.dot(axism)/1.5;
                        double a3=i3.dot(axism)/1.5, a4=i4.dot(axis1)/1.5;
                        out.mean+=frac*(a0+2*a2+2*a3+a4)/6;
                        out.mean_square+=frac*(a0*a0+2*a2*a2+2*a3*a3+a4*a4)/6;
                        out.phase_square+=frac*(i.norm()+2*i2.norm()+2*i3.norm()+i4.norm())/6;
                        out.peak=std::max({out.peak,i.top(),(i+increment).top()});
                        out.net_power+=frac*(i+i2*2+i3*2+i4).dot(voltage)/6.;
                    }
                    i=i+increment;
                }
            }
        }
        out.residual=std::max(out.residual,std::abs(i.x+i.y+i.z));
    }
}
}
int main() {
    Input p{};
    std::cout<<std::setprecision(16);
    while (std::cin>>p.voltage>>p.rate>>p.resistance>>p.inductance
                  >>p.constant>>p.mechanical>>p.request>>p.pairs>>p.angles>>p.steps) {
        Result z;
        resolve(p,z);
        double n=p.angles, a=z.mean/n;
        std::cout<<a<<' '<<std::sqrt(std::max(0.,z.mean_square/n-a*a))
            <<' '<<z.peak<<' '<<.5*(z.zero_sample+z.mid_sample)/n
            <<' '<<z.net_power/n<<' '<<z.residual<<' '<<z.phase_square/n<<'\n';
    }
    return std::cin.eof()?EXIT_SUCCESS:EXIT_FAILURE;
}
