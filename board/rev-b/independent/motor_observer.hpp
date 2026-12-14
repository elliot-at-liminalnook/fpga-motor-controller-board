// Passive observer in the temporary copy of revb/rtl/plant.cpp.
// Each row spans constant terminal voltages at 36 MHz, one axis only.
// Primary current readings are diagnostic outputs. Never use them to
// reinitialize the independent flux state after the first interval.
#include <cstdio>

static int segment = -1;
struct Interval {
    FILE* stream = nullptr;
    int cycles = 0, section = -1;
    double terminal[3]{}, current[3]{};
    void close_row() {
        if (cycles) {
            assert(stream);
            int result=std::fprintf(stream,"%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g\n",
                section,cycles,terminal[0],terminal[1],terminal[2],
                current[0],current[1],current[2]);
            assert(result>0);
            cycles=0;
        }
    }
    void record(int axis, const double* volts) {
        if (!stream) {
            stream=std::fopen(axis==0?"A.csv":"B.csv","w");
            assert(stream);
            std::fputs("window,ticks,u,v,w,a,b,c\n",stream);
        }
        int code=capture?segment:-1;
        bool changed=code!=section;
        for (int k=0;k<3;k++)
            changed |= std::abs(terminal[k]-volts[k])>1.e-9;
        if (changed || cycles==900) close_row();
        for (int k=0;k<3;k++) {
            if (!cycles) terminal[k]=volts[k];
            current[k]=phase[axis][k];
        }
        cycles++;
        section=code;
    }
    ~Interval() {
        close_row();
        if (stream) {
            int result=std::fclose(stream);
            assert(result==0);
        }
    }
};
static Interval observer[2];
