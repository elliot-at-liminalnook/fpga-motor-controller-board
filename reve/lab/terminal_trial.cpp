#include "terminal.hpp"
#include <random>
#include <iostream>
#include <iomanip>

using namespace terminal;

int main() {
    std::mt19937_64 gen(912475);
    auto unit=[&](){return double(gen()>>11)*0x1.0p-53;};
    double peak_v=0.,peak_area=0.,peak_edge=0.,peak_work=0.,peak_A=0.,diff=0.;
    for(int trial=0;trial<512;trial++) {
        double gain=.8*unit();
        Shape cap{4.e-9,gain,.125,.5};
        double x=unit()*1.8-.4;
        peak_v=std::max(peak_v,std::abs(x-cap.voltage(cap.charge(x))));
        // Compare the primitive for charge in either direction with direct
        // area integration. Invert charge independently using bisection.
        double start=cap.charge(unit());
        double raw=unit()*3.-1.;
        double sum=0.;
        constexpr int K=2048;
        for(int j=0;j<K;j++) {
            double target=start+(raw-start)*(j+.5)/K;
            double lo=-cap.limit,hi=1.+cap.limit;
            for(int n=0;n<44;++n) {
                double z=.5*(lo+hi);
                double q=z<0.?z*(1.+2.*gain):(z>1.?1.+(z-1.)*(1.+2.*gain):
                    z+gain*(4.*z*z*z-6.*z*z+2.*z));
                if(q<target)lo=z;else hi=z;
            }
            sum+=.5*(lo+hi);
        }
        double exact=cap.integral(start,cap.clamp(raw),raw);
        peak_area=std::max(peak_area,std::abs(exact-sum/K));
    }
    int noisy=0;
    for(int trial=0;trial<150;trial++) {
        double speed=unit()*900.-450.;
        double K=unit()*.13,L=(unit()*40.+6.)*1.e-6,R=.015+unit()*.04;
        int pairs=2+int(unit()*21);
        double theta=6.*unit();
        C initial={unit()*15.-7.5,unit()*15.-7.5};
        switched::Winding reference({R,L,K,double(pairs)},speed,theta,initial);
        Driver model{3.e-9,.6,1.,0.,0.,0.,0.,8.e-9,3,{.5,.5,.5}};
        Three m{model,{R,L,L,pairs,initial*rot(-theta)},{},{},42.};
        Point data[lattice+3];
        for(int i=0;i<lattice+3;i++) {
            double a=theta+speed*pairs*tick*(i-1)/lattice;
            data[i]={speed,std::cos(a),std::sin(a),K*std::cos(a)/1.5,K*std::sin(a)/1.5};
        }
        auto save=[](int,Converter&,Phases,Phases){};
        for(int slot=0;slot<3;slot++) {
            unsigned width[3];
            for(auto &s:width)s=112+unsigned(unit()*1176.);
            Crossings crossings[3]{};
            auto ledger=m.solve(data,slot,width,crossings,save);
            peak_work=std::max(peak_work,std::abs(ledger.residual()));
            double prior=0.;
            std::array<double,6> times{};
            for(int j=0;j<3;j++) {
                times[j]=(1400.-width[j])*timer;
                times[j+3]=(1400.+width[j])*timer;
                peak_edge=std::max(peak_edge,std::abs(2*width[j]*timer-crossings[j].area));
                need(crossings[j].changes==2 && std::abs(crossings[j].up-times[j])<1.e-15
                       && std::abs(crossings[j].down-times[j+3])<1.e-15,"angle or width");
            }
            std::sort(times.begin(),times.end());
            Work sum;
            for(int step=0;step<7;step++) {
                double next=step<6?times[step]:carrier;
                if(next>prior+1.e-16) {
                    double radius=std::abs(.5*(prior+next)-.5*carrier);
                    auto f=[&](int h){return radius<width[h]*timer?42.:0.;};
                    auto path=reference.make({f(0),f(1),f(2)});
                    reference.advance(path,next-prior,sum);
                }
                prior=next;
            }
            C real=m.winding.state*rot(theta+speed*pairs*(slot+1)*carrier);
            peak_A=std::max(peak_A,std::abs(real-reference.current));
        }
        for(double dt:{16.e-9,4.e-9,1.e-9}) {
            auto alternative=m;
            auto fine=m;
            Driver stage{(unit()+.6)*3.e-9,unit()*.7,1.2,30.e-9,
                       (unit()+.3)*155.e-9,12.e-9,5.e-9,dt,2,{.5,.5,.5}};
            alternative.p=fine.p=stage;
            fine.p.step=.25e-9;
            fine.p.slices=6;
            Crossings a[3]{},b[3]{};
            unsigned width[3]={650,668,655};
            auto x=alternative.solve(data,0,width,a,save);
            auto y=fine.solve(data,0,width,b,save);
            peak_work=std::max({peak_work,std::abs(x.residual()),std::abs(y.residual())});
            diff=std::max(diff,std::abs(alternative.winding.state-fine.winding.state));
            for(int j=0;j<3;j++)if(a[j].changes!=2)++noisy;
        }
    }
    std::cout<<std::setprecision(10)<<peak_v<<" "<<peak_area<<" "<<peak_edge<<" "<<peak_work
             <<" "<<peak_A<<" "<<diff<<" "<<noisy<<"\n";
    need(peak_v<1.e-11 && peak_area<4.e-7 && peak_edge<1.e-15 &&
         peak_work<1.e-12 && peak_A<.0005 && diff<.02,"accuracy trial");
}
