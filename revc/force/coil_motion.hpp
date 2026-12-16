// For a single visit. A second terminal reader measures voltage over
// the completed frame. Neither the true motor constant nor the true
// position enters the motion estimate. No pressure input.
struct CoilMotion {
    static constexpr int history=256, blur=14,span=140;
    static constexpr double seconds=.00005;
    static constexpr unsigned alarm=1u<<26;
    struct Tick {
        double v=0.,i=0.,amps=0.,time=0.,position=0.,offset=0.,mean=0.;
    };
    Tick data[history]={};
    bool possible[4]={true,true,true,true};
    int lag=-1,active=0;
    double voltage=0.,current=0.,box=0.;
    bool ready=false,failed=false;
    double eq[4][5]={},gain[4]={};

    static double terminal(int j,double v) {
        // Independent idealized 0.5 mV converter. Deterministic error
        // stimulus with an RMS of about 0.25 mV, gain and fixed bias.
        unsigned x=(unsigned(j)+94621u)*2654435761u;
        x^=x>>16;
        x*=2246822519u;
        x^=x>>13;
        double noise=.0008660254*(double(x&65535u)/65535.-.5);
        return .0005*std::round((v*1.007+.003+noise)/.0005);
    }
    Tick& at(int n){return data[(n+history)%history];}
    void add(int now,int step){
        auto& end=at(now);
        auto& old=at(now-step);
        double z[]={(end.v-old.v)*100.,(end.i-old.i)*1000.,
                   end.amps-old.amps,(end.time-old.time)*100.,end.position-old.position};
        for(int i=0;i<4;++i)for(int j=0;j<5;++j)eq[i][j]+=z[i]*z[j];
    }
    bool solve(){
        for(int i=0;i<4;++i){
            int best=i;
            for(int k=i+1;k<4;++k)
                if(std::abs(eq[k][i])>std::abs(eq[best][i]))best=k;
            if(!(std::abs(eq[best][i])>1.e-11))return false;
            if(best!=i)for(int k=0;k<5;++k)std::swap(eq[i][k],eq[best][k]);
            double diag=eq[i][i];
            for(int k=0;k<5;++k)eq[i][k]/=diag;
            for(int r=0;r<4;++r)if(r!=i){
                double weight=eq[r][i];
                for(int k=0;k<5;++k)eq[r][k]-=weight*eq[i][k];
            }
        }
        double factors[]={100.,1000.,1.,100.};
        for(int i=0;i<4;++i)gain[i]=eq[i][4]*factors[i];
        return gain[0]>.2 && gain[0]<.8 && gain[1]<0. && gain[2]<0. &&
               std::isfinite(gain[3]);
    }
    unsigned check(int j,double applied_last,double wire,double reported,double position,double target) {
        if(j){
            voltage+=terminal(j-1,applied_last)*seconds;
            current+=.5*(wire+at(j-1).amps)*seconds;
        }
        at(j)={voltage,current,wire,seconds*j,0.,0.,0.};
        if(j<640){
            if(j>=4)for(int n=0;n<4;++n)if(at(j-n).amps!=reported)possible[n]=false;
            if(j==639){
                int matches=0;
                for(int k=0;k<4;++k)if(possible[k]){lag=k;++matches;}
                failed=matches!=1;
            }
            return target>0.?alarm:0u;
        }
        if(failed)return target>0.?alarm:0u;
        auto& sample=at(j-lag);
        sample.position=position;
        if(!ready && target<=0.){
            for(int step:{20,50,100,175}){
                int other=j-lag-step;
                if(other>=1000 && other<7400 && other%4==0)add(j-lag,step);
            }
            return 0;
        }
        if(target<=0.)return 0;
        if(!ready) {
            ready=j>=7580 && solve();
            if(!ready){failed=true;return alarm;}
        }
        auto& x=at(j);
        x.offset=1.e6*(gain[0]*sample.v+gain[1]*sample.i+gain[2]*sample.amps+
                         gain[3]*sample.time-sample.position);
        box+=x.offset;
        if(active>=blur)box-=at(j-blur).offset;
        x.mean=box/blur;
        ++active;
        // A single previous mean is sufficient evidence. Start as soon
        // as two consecutive averages exist, expire the oldest at 7 ms.
        for(int d=1;d<=span && d<=active-blur;++d)
            if(x.mean-at(j-d).mean>4.7625)return alarm;
        return 0;
    }
};
