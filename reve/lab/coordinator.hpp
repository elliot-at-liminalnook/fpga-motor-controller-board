#pragma once
// Host-only cooperative circuit scheduler. Each branch retains its C++ call stack.
// A single thread advances every connected feeder to a common charge boundary.
#include <ucontext.h>
#include <cstddef>
#include <cmath>
#include <stdexcept>
namespace assembly {
constexpr int maximum=8;
struct Cancel {};
struct Driver {
    ucontext_t task[maximum]{};
    ucontext_t parent{};
    int active=0,code=0;
    double boundary=0.,applied=0.,demand=0.;
    bool ended[maximum]{};
    void transfer() {
        if(swapcontext(&task[active],&parent))std::terminate();
        if(code)throw Cancel{};
    }
    void arrive(double time,double begin,double &until) {
        if(time+1.e-15>=boundary)transfer();
        if(begin+until>boundary+1.e-15)until=boundary-begin;
    }
};
static thread_local Driver *clocked=nullptr;
inline void align(double t,double start,double &until){clocked->arrive(t,start,until);}
inline double source(){return clocked->applied;}
inline void draw(double charge){clocked->demand+=charge;}
}
