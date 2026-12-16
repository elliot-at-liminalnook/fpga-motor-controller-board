// Early travel check for a single dry contact. Only receives the
// unfiltered, time-aligned travel and force words plus the granted mode.
struct Extension {
    static constexpr int samples=20;
    static constexpr long long start_ugf=6000;
    static constexpr long long spare_nm=6350;
    int count=0;
    bool ready=false;
    long long p[samples]={},f[samples]={};
    long long x=0,y=0,least=0;
    unsigned inspect(double position,double force,double target) {
        if(target<=0.)return 0;
        int i=count%samples;
        x-=p[i];
        y-=f[i];
        p[i]=std::llround(position*1.e9);
        f[i]=std::llround(force*(1.e6/.00980665));
        x+=p[i];
        y+=f[i];
        ++count;
        // At 6.25 N/m each microgram-force accounts for 1.569064 nm.
        // Look for travel relative to ANY previous apparent surface
        // after engagement. A falling force can also reveal excess motion.
        long long plane=1000000LL*x-1569064LL*y;
        if(!ready && count>=samples && y>=samples*start_ugf) {
            ready=true;
            least=plane;
        }
        if(!ready)return 0;
        least=std::min(least,plane);
        return plane-least>1000000LL*samples*spare_nm?33554432u:0;
    }
};
