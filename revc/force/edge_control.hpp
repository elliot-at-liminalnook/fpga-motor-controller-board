#pragma once
#include <cmath>
#include <algorithm>

// Experimental host-side correction. Uses only target history, the current
// shaft reading, nominal gear rating, and the existing outer task bounds.
// All cases still traverse the original independent clipping and monitors.
namespace precision {
struct Edges {
    double previous = 0.;
    int sign = 0;
    double adjust(int method, double target, double seen, double ordinary,
                  double lo, double hi) {
        const double change = target - previous;
        previous = target;
        if (method == 0) return ordinary;
        if (method == 1) {
            if (change != 0.) sign = (change > 0. ? 1 : -1);
        } else if (method == 2) {
            const double gap = target - seen;
            if (gap > .00020) sign = 1;
            else if (gap < -.00020) sign = -1;
        } else if (method == 3) {
            // Aim toward the next target, with hysteresis on noisy feedback.
            const double gap = target + 2.*change - seen;
            if (gap > .00015) sign = 1;
            else if (gap < -.00015) sign = -1;
        } else {
            throw std::logic_error("unknown experimental outer controller");
        }
        return sign == 1 ? hi : sign == -1 ? lo : target;
    }
};
}
