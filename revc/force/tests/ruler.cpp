// Unit tests for the two-rate feedback, independent travel bound and readouts.
#include <cassert>
#include <sstream>
#include "../wrist/stylus.hpp"
#include "../wrist/shadow.hpp"
namespace stylus {
#include "../wrist/sight.hpp"
#include "../wrist/difference.hpp"
#include "../wrist/ruler.hpp"
#include "../wrist/crossover.hpp"
#include "../wrist/inertial.hpp"
#include "../wrist/witness.hpp"
}
int main() {
    using namespace stylus;
    Ruler scale;
    scale.skew=.5;
    // Quantized boundaries at -0.5, +1.0, +1.5, +3.0.
    int j=0;
    for(int i=-5;i<=5;++i) {
        for(auto p:{-.501,-.499,.999,1.001,1.499,1.501}) {
            int c=(p<-.5?-1:p<1.?0:p<1.5?1:2)+i*2;
            assert(scale.observe(j++,p+i*2,0.,1.)==c);
        }
    }
    scale=Ruler{};
    scale.delay=2;scale.every=2;scale.shift=4;scale.lost=-1;
    for(int i=0;i<12;++i)
        assert(scale.observe(i,4.+i,0.,1.)==(i<2?0.:2.+(i/2)*2)-(i>=4));
    Transitions suspect;
    suspect.span=8.;
    for(int i=0;i<=20;++i)assert(!suspect.check(double(i),true));
    assert(suspect.check(22.,true));
    assert(!suspect.check(-60.,false));
    CrossOver filter;
    std::istringstream param("1 5 .02");
    filter.configure(param);
    assert(filter.follow(.0007,0.,399)==.0007);
    assert(filter.follow(0.,0.,400)==0.);
    double step=3.175e-6;
    double moved=filter.follow(step,0.,401);
    assert(std::abs(moved-step*(1.-std::exp(-.00005*5.*2.*std::acos(-1.))))<1.e-16);
    assert(std::abs(filter.follow(.0008,0.,402)-.00078)<1.e-13);
    for(int i=403;i<=30000;++i)moved=filter.follow(step,.0002,i);
    assert(std::abs(moved-step)<1.e-14);
    assert(filter.follow(.0001,0.,-1)==.0001);
    assert(!filter.engaged);
    Attenuate v;
    std::istringstream settings(".068 47 .010");
    v.read(settings);
    for(int i=0;i<=5000;++i)assert(v.command(9.7,true,i)==0.);
    assert(v.command(1.e4,true,5001)==.01);
    assert(v.command(1.e4,false,5002)==0.);
    // Quantized copies lag the independent tap by two words.
    Pair channel;
    Witness w;
    w.check=true;
    Reading r;
    const double unit=Witness::unit;
    for(int i=0;i<2100;++i) {
        channel.serial=i;
        channel.near.output=channel.far.output=unit*.001*i;
        channel.near.coarse.output=unit*.022;
        r.serial=std::max(0,i-2);r.force=unit*.001*r.serial;
        assert(!w.inspect(r,channel,0.));
    }
    r.force=0.;
    assert(!w.inspect(r,channel,0.));
    assert(w.inspect(r,channel,0.)==524288u);
    r.force=unit*.001*r.serial;
    channel.near.coarse.output=r.force+unit*(.022+.033);
    for(int i=0;i<639;++i)assert(!w.inspect(r,channel,unit));
    assert(w.inspect(r,channel,unit)==1048576u);
}
