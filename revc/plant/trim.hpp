#pragma once
#include <algorithm>
#include <cstdint>
#include <stdexcept>
#include <cmath>

namespace trim {
// Source and proposed corrections have already been rounded to their
// transmitted units. Use a widened calculation before any narrowing.
inline int encode(int target,int proposed,unsigned tenths,int cap) {
    if(!(tenths>=7 && tenths<=9 && cap>0 && cap<=100000000 &&
         target>=-cap && target<=cap && proposed>=-cap && proposed<=cap))
        throw std::logic_error("force command word");
    int limit=std::min(cap,int(10ll*std::abs(target)/tenths));
    return target<0 ? std::clamp(proposed,-limit,0):std::clamp(proposed,0,limit);
}
inline unsigned profile(double eta) {
    long v=std::lround(10*eta);
    if(v<7 || v>9 || std::abs(eta-v*.1)>1.e-9)
        throw std::logic_error("uncalibrated trim scale");
    return unsigned(v);
}
} // namespace trim
