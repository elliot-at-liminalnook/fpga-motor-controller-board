#pragma once
#include <stdexcept>

namespace bench {
// Target winding for each lead in controller order. Both current
// signal paths are on the drive side of the simulated connector.
struct Plug {
    unsigned dest[3]{0,1,2};
    void route(unsigned key) {
        if(key>=6) throw std::logic_error("undefined wiring");
        const unsigned order[6][3]={
            {0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
        for(int k=0;k<3;k++) dest[k]=order[key][k];
    }
    unsigned word(unsigned pins) const {
        unsigned result=0;
        for(unsigned k=0;k<3;k++) result|=((pins>>k)&9u)<<dest[k];
        return result;
    }
};
}
