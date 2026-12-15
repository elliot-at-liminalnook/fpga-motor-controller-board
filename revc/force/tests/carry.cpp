// Stand-alone tests of the same arithmetic inserted in the Thumb build.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <limits>
struct Settings { unsigned half; };
struct History { float fraction[3]; unsigned fault; };
struct Output { float vu, vv, vw; unsigned pulse[3]; unsigned stop; };
void apply(Settings *s, History *h, Output *out) {
    if (h->fault) { out->stop = h->fault; return; }
    #include "../carry.inc"
}
int main() {
    for (unsigned half : {840u, 1400u, 4096u}) {
        Settings s{half};
        History h{};
        long long count[3]{};
        double ideal[3]{};
        // Deliberately use exact binary fractions for the unrounded sum.
        for (int n = 0; n != 20000; ++n) {
            float v[] = {float(256+(n*9)%512)/1024.f,
                         float(300+(n*5)%400)/1024.f, 0.50048828125f};
            Output out{v[0], v[1], v[2], {}, 0};
            apply(&s, &h, &out);
            assert(!out.stop);
            for (int j = 0; j < 3; ++j) {
                count[j] += out.pulse[j];
                ideal[j] += double(v[j])*half;
                assert(std::abs(ideal[j]-count[j]) <= .5);
                assert(ideal[j]-count[j] == h.fraction[j]);
            }
        }
        Output out{.08f,.92f,.5f, {}, 0};
        apply(&s,&h,&out);
        assert(!out.stop && out.pulse[0]*25 >= 2*half && out.pulse[1]*25 <= 23*half);
    }
    Settings s{1400};
    for (int channel = 0; channel < 3; ++channel) {
        for (float v : {-1.f, .5001f, std::numeric_limits<float>::quiet_NaN(),
                        std::numeric_limits<float>::infinity()}) {
            History h{};
            h.fraction[channel] = v;
            Output out{.4f, .5f, .6f, {}, 0};
            apply(&s, &h, &out);
            assert(out.stop == 128u && !out.pulse[0] && !out.pulse[1] && !out.pulse[2]);
            out.stop = 0;
            h.fraction[channel] = 0.f;
            apply(&s, &h, &out);
            assert(out.stop == 128u);
        }
    }
    for (float bad : {0.f, .079f, .921f, 1.f, std::numeric_limits<float>::quiet_NaN()}) {
        History h{};
        Output out{.4f,.5f,bad,{},0};
        apply(&s,&h,&out);
        assert(out.stop == 128u && !out.pulse[0] && !out.pulse[1] && !out.pulse[2]);
    }
}
