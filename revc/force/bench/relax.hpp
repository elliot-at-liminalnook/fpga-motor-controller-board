#pragma once
#include "base.hpp"

namespace touch {
// For a constant voltage over h, i(t)=i(0)+delta*(1-exp(-Rt/L)).
// The last two factors give mean and mean square of that multiplier.
struct Relax {
    double end, mid, mean, square;
    explicit Relax(double z) :
        end(-std::expm1(-z)), mid(-std::expm1(-.5*z)), mean(1.-end/z),
        square(1.-end*(1.+.5*end)/z) {
        require(z>1.e-6 && z<50., "current time resolution");
        if(z<.002) {
            mean = z*(.5+z*(-1./6.+z*(1./24.-z/120.)));
            square = z*z*(1./3.+z*(-.25+z*(7./60.-z/24.)));
        }
    }
};
} // namespace touch
