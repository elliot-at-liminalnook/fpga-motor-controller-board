// Only the dry stationary probe mode. No object state or calibration
// weights from the simulated world enter the check. A veto can never
// increase authorization. Position is in m, force and active target in N.
struct SurfaceWatch {
    static constexpr double unit=.00980665;
    static constexpr int N=20;
    int ticks=0,identical=0,engage=-1;
    long long previous=0,sample[N]={},sum=0,datum=0;
    unsigned inspect(double position,double force,double command) {
        if(command<=0.)return 0;
        // Round observations separately. One microgram-force bends
        // the nominal 7.5 N/m support by 1.30755 nm.
        long long r=std::llround(force*(1.e6/unit));
        long long p=std::llround(position*1.e9);
        long long g=std::llround(command*(1.e6/unit));
        if(g!=25000 && g!=50000)return 16777216u;
        unsigned tag=0;
        if(ticks && std::abs(r-previous)>7500)tag|=2097152u;
        identical=ticks && previous==r?identical+1:1;
        if(identical>=40)tag|=4194304u;
        previous=r;
        int i=ticks%N;
        long long estimated=p-std::llround(r*1.3075533333333333);
        sum+=estimated-sample[i];
        sample[i]=estimated;
        if(engage<0 && 5*r>=3*g)engage=ticks;
        if(engage>=0) {
            if(ticks==engage+400)datum=sum;
            if(ticks>engage+400 && std::abs(sum-datum)>N*10000LL)tag|=8388608u;
        }
        ++ticks;
        return tag;
    }
};
