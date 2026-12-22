#pragma once
// Observer only. Integrate line-minus-load current on an independent uniform
// grid. Recheck both total charge and second moment in the Python caller.
namespace spectrum {
struct Sample {
    double *output;
    double frequency;
    int length;
    void collect(double start,double span,double amps) {
        if(!output)return;
        double lo=start*frequency;
        double hi=lo+span*frequency;
        int left=static_cast<int>(lo);
        int right=static_cast<int>(hi);
        for(int j=left;j<=right && j<length;j++) {
            output[j]+=amps*(std::min(hi,double(j+1))-std::max(lo,double(j)));
        }
    }
};
static thread_local Sample probe;
extern "C" void sample_amp(double *output,int n,int rate) {
    probe={output,double(rate),n};
}
}
