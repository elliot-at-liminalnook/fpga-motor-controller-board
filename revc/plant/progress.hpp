#pragma once
#include <array>
#include <cstdint>

// Candidate for a 2 kHz host position task. Keep the force channel separate.
// Small positive motions from horizontal only. Lengths are in millimetres.
struct Progress {
    static constexpr unsigned window=8;
    static constexpr double rad=6.28318530717958647692/65536.;
    struct Sample { uint16_t shoulder,elbow; double goal; };
    std::array<Sample,window> ring{};
    unsigned slot=0,history=0,percent=25;
    static int distance(unsigned now,unsigned old) {
        return int((now+32768u-old)&65535u)-32768;
    }
    bool blocked(unsigned shoulder,unsigned elbow,double h,double e) {
        double goal=400.*h+160.*e;
        auto previous=ring[slot];
        ring[slot]={uint16_t(shoulder),uint16_t(elbow),goal};
        slot=(slot+1)%window;
        if(history<window){++history;return false;}
        const double planned=goal-previous.goal;
        if(goal<1. || planned<.30)return false;
        const double got=rad*(400.*distance(shoulder,previous.shoulder)
                            +160.*distance(elbow,previous.elbow));
        return got*100.<=percent*planned;
    }
};
