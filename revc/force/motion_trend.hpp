// Remove at most 40 nm per frame of trend in the electrical residual.
// The correction has no input from commanded or measured pressure.
// A positive residual means the ruler reports too little advance.
struct MotionTrend {
    static constexpr int gap=200, width=256, spacing=640;
    double accumulated=0.,sum=0.;
    bool warm=false;
    template<typename History> double correction(int j,History value) {
        const int t=j-gap;
        // The first lookup uses stored sensor history. Hardware would
        // need time for this initialization before allowing contact.
        if(!warm){
            for(int k=t-width;k<t;++k)sum+=value(k)-value(k-spacing);
            warm=true;
        }else{
            sum+=value(t-1)-value(t-1-spacing);
            sum-=value(t-1-width)-value(t-1-width-spacing);
        }
        accumulated+=std::clamp(sum/(width*spacing),-.04,.04);
        return accumulated;
    }
};
