#pragma once
#include "servo.hpp"
#include <cmath>
#include <istream>
#include <stdexcept>

// Continue past the expected wall until a local sample confirms contact.
// Smoothly blend into and out of the cruise speed. The shape and length
// are independent of the hidden barrier position.
struct Approach {
    int duration=0,ramp=0;
    static constexpr double tick=.00005;
    void configure(std::istream& is) {
        if(!(is>>duration>>ramp) || duration<0 || ramp<0 ||
          (duration && (ramp<10 || 2*ramp>duration || duration>7000)) ||
          (!duration && ramp))
            throw std::invalid_argument("search timing");
    }
    servo::Target motion(int k,double stroke) const {
        if(k<=0)return {};
        if(k>=duration)return {stroke,0.,0.,0.};
        double cruise=stroke/((duration-ramp)*tick);
        if(k>=ramp && k<=duration-ramp)
            return {cruise*(k-.5*ramp)*tick,cruise,0.,0.};
        bool end=k>duration-ramp;
        double s=(end?duration-k:k)/double(ramp);
        double q=cruise*ramp*tick*s*s*s*(1.-.5*s);
        double a=6.*s*(1.-s)*cruise/(ramp*tick);
        return {end?stroke-q:q,cruise*s*s*(3.-2.*s),end?-a:a,0.};
    }
    void update(int j,servo::Target& h,servo::Target& e) const {
        if(!duration)return;
        h=motion(j-400,.08);
        e=motion(j-400,.04);
    }
};
