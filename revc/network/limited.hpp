#pragma once
#include "discipline.hpp"

namespace sync_test {
// Keep the original 16 eligible frames. Limit the number actually changed
// to avoid biasing the separate pulse monitor's 32-period clock estimate.
struct Limited:Discipline {
    using Discipline::Discipline;
    static constexpr int ceiling=8;
    bool load(Count reference,const Marker& p) {
        if(!Discipline::load(reference,p))return false;
        if(trim.units>ceiling)trim.units=ceiling;
        if(trim.units< -ceiling)trim.units=-ceiling;
        return true;
    }
};
}
