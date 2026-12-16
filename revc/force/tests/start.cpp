// Standalone authorization checks. No motor controller or plant code.
#include <cassert>
#include <cmath>
#include <initializer_list>
namespace touch {
using std::abs;
static constexpr double tau=6.283185307179586;
#include "../repeat_start.hpp"
}
int main(){
    using namespace touch;
    for(const int sign:{-1,0,1}){
        assert(!configure_start(sign*.021,sign*-.012,sign,2801,2));
        Burst malformed{};
        assert(!malformed.valid(NAN));
        assert(!malformed.valid(4.));
        Burst at{};
        for(int j=0;j<2801;j++){
            double command=4.+.020*sign*std::sin(j/10*std::acos(-1.)/20.);
            assert(at.valid(command));
        }
        assert(!at.valid(4.));
        assert(!at.valid(4.));
        Burst b{};
        for(int j=0;j<10;j++)assert(b.valid(4.));
        assert(!b.valid(4.00005));
        assert(!b.valid(4.+.020*sign*std::sin(std::acos(-1.)/20.)));
    }
    assert(configure_start(.021,.012,0,400,2));
    assert(configure_start(.025,.025,1,400,2));
    Burst bad{};
    assert(!bad.valid(4.));
    assert(configure_start(NAN,0.,1,400,2));
    assert(configure_start(.01,0.,5,400,2));
    assert(configure_start(.01,0.,1,15000,2));
    assert(configure_start(.01,0.,1,400,3));
}
