// A transient learned from earlier visits. Never apply it on its own.
static std::array<double,1600> entry_trim{};
extern "C" int set_opening(const double* data,int n) {
    entry_trim.fill(0.);
    if(!data || n!=int(entry_trim.size())) return -1;
    for (int t=0;t<n;t++)
        if(!std::isfinite(data[t]) || std::abs(data[t])>.035) return -1;
    for (int t=0;t<n;t++) entry_trim[t]=data[t];
    return 0;
}
inline double add_opening(double wave,int frame,double bound){
    if(previous_cycle.strategy!=2 || frame<0 || frame>=int(entry_trim.size()))return wave;
    return std::clamp(wave+entry_trim[frame],-bound,bound);
}
