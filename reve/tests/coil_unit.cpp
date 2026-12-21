#include "../lab/coil.hpp"
#include "../lab/transducer.hpp"
#include <iostream>
#include <iomanip>
#include <random>

using namespace switched;
int main() {
    double worst=0.,work=0.,residual=0.,sensor=0.,nonlinear=0.;
    std::mt19937_64 gen(61441);
    auto u=[&](){return double(gen()>>11)*0x1.0p-53;};
    int episodes=0;
    for(int k=0;k<160;++k) {
        double phi=u()*6.,speed=u()*600.-300.;
        Motor p{.012+u()*.088,(5+35*u())*1.e-6,u()*.145,1.+int(21.*u())};
        C initial={u()*10.-5.,u()*8.-4.};
        Winding exact(p,speed,phi,initial);
        field::Axis linear{p.L};
        field::Coil coil{linear,linear,p.pairs,p.K,{p.R,p.R,p.R},rot(phi),initial*rot(-phi)};
        coil.validate();
        auto coupled=coil;
        coupled.q={p.L*.75,.55,6.};
        coupled.u={p.L*1.25,.66,9.};
        coupled.R[0]*=1.30;
        coupled.validate();
        Receiver rx[3];
        double lead=(u()*.96+.39)*1e-6;
        field::Filter obs{lead,1.0e-6,.15e-6};
        obs.check();
        for(auto &r:rx)r.prepare({lead,1e-6,.15e-6},p.R/p.L,p.pairs*speed);
        Work ledger;
        for(int n=0;n<14;++n) {
            Phases pole;
            for(auto &v:pole)v=u()>.5?35.:0.;
            double t=(.6+u()*4.)*1e-6;
            auto path=exact.make(pole);
            constexpr int pieces=128;
            for(int it=0;it<pieces;++it) {
                auto before=coil.phase();
                coil.step(t/pieces,pole,speed);
                obs.step(before,coil.phase(),t/pieces);
                coupled.step(t/pieces,pole,speed);
            }
            exact.advance(path,t,ledger);
            for(int m=0;m<3;++m) {
                Segment r(rx[m],path,m);
                r.advance(rx[m],t,rot(exact.w*t),std::exp(-exact.r*t));
                sensor=std::max(sensor,std::abs(obs.y[m]-rx[m].second));
            }
            worst=std::max(worst,std::abs(exact.current-coil.unit*coil.i));
            work=std::max({work,std::abs(coil.totals.source-ledger.electrical_J),
                    std::abs(coil.totals.heat-ledger.copper_J),
                    std::abs(coil.totals.shaft-ledger.shaft_J),
                    std::abs(coil.totals.energy-ledger.field_J)});
            residual=std::max(residual,std::abs(coil.totals.balance()));
            nonlinear=std::max(nonlinear,std::abs(coupled.totals.balance()));
            ++episodes;
        }
    }
    std::cout<<std::setprecision(10)<<"{\"intervals\":"<<episodes
             <<",\"error_A\":"<<worst<<",\"work_J\":"<<work
             <<",\"linear_J\":"<<residual<<",\"analog_A\":"<<sensor
             <<",\"nonlinear_J\":"<<nonlinear<<"}\n";
    need(worst<1.e-7 && work<1.e-9 && residual<1.e-9 && nonlinear<1.e-8 && sensor<.0005,
         "response check");
}
