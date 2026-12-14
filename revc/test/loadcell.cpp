#include "../plant/loadcell.hpp"
#include <iostream>
#include <iomanip>
#include <complex>
static void require(bool test) {
    if(!test) throw std::runtime_error("unverified bridge timing");
}
int main() {
    using namespace strain;
    using namespace std::complex_literals;
    // Recover all phases of the impulse response before downsampling.
    double total=0.,center=0.,worst=0.;
    std::array<double,512> weight{};
    for(unsigned h=0;h<512;h++) {
        Filter f;
        double v=-1.;
        for(unsigned k=0;k<512;k++) f.push(k+h==511?1.:0.,v);
        weight[h]=v;
        total+=v;center+=h*v;
        if(h>=380) require(std::abs(v)<1.e-15);
    }
    require(std::abs(total-1.)<1.e-12 && std::abs(center-189.5)<1.e-9);
    auto sinc=[](double x){return std::sin(x)/x;};
    for(double hz:{50.,100.,1000.,3600.,7200.,20000.,40000.,60000.}) {
        std::complex<double> response{};
        double w=std::acos(-1.)*hz/921600.;
        for(unsigned k=0;k<512;k++) response+=weight[k]*std::exp(-2i*w*double(k));
        double ideal=std::pow(sinc(64*w)/sinc(w),5)*std::cos(64*w);
        worst=std::max(worst,std::abs(response-ideal*std::exp(-2i*w*center)));
    }
    require(worst<1.e-12);
    Channel x;
    x.prepare(50.,100.,0.);
    int seen=0;double err=0.;
    for(int tick=1;tick<=200000;tick++) {
        double moment=tick<=100000 ? 9.349 : -15.238;
        if(!x.tick(moment)) continue;
        seen++;
        require(tick==seen*5000+720);
        if((tick>20000 && tick<100000) || tick>120000) err=std::max(err,std::abs(x.indicated-moment));
    }
    require(seen==39 && !x.overload && err<.000024);
    x.lost=true;
    for(int i=0;i<30000;i++) require(!x.tick(60.));
    require(x.overload && x.delivered==39);
    Channel y;
    double squares=0.,mean=0.;
    for(int i=0;i<100000;i++) {
        double n=y.random();
        mean+=n/1.e5;squares+=n*n/1.e5;
    }
    require(std::abs(mean)<.01 && std::abs(squares-1.)<.02);
    std::cout<<std::setprecision(12)<<"{\"group_delay_us\":"<<center/921600.*1.e6
             <<",\"transfer_error\":"<<worst<<",\"max_quant_error_Nm\":"<<err
             <<",\"mean\":"<<mean<<",\"mean_square\":"<<squares<<"}\n";
}
