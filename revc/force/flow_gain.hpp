// Dedicated to the unmarked surface comparison. Only use exposure time,
// two reported heights and the three scheduled stops in the light scan.
struct OpticalGainTest {
    int end=0;
    double right=1.;
    bool adjust=false,zero=false;
};
static OpticalGainTest recipe;
extern "C" void schedule_flow(int end,double right,int adjust,int zero){
    recipe={end,right,bool(adjust),bool(zero)};
}

struct OpticalScale {
    double sum[3][2]{},factor[2]{1.,1.},origin[2]{};
    int count[3]{},previous=-1;
    bool sealed=false;
    void visit(int j,const ReportedPose& sample){
        if(sealed)return;
        if(previous<sample.stamp){
            previous=sample.stamp;
            for(int k=0;k<3;++k){
                int gap=recipe.end-7600*(2-k)-previous;
                if(gap>0 && gap<=1000){
                    sum[k][0]+=sample.a;
                    sum[k][1]+=sample.b;
                    ++count[k];
                }
            }
        }
        // More than a full observation period after the final stop.
        if(j<recipe.end+320)return;
        sealed=true;
        if(!recipe.adjust)return;
        for(int k=0;k<3;++k)require(count[k]>=5,"too few optical observations");
        for(int i=0;i<2;++i){
            double low=.5*(sum[0][i]/count[0]+sum[2][i]/count[2]);
            double difference=low-sum[1][i]/count[1];
            require(difference>.00225 && difference<.00375,"optical scale out of range");
            factor[i]=.003/difference;
            if(recipe.zero)origin[i]=low;
        }
    }
    double span(const ReportedPose& p)const {
        return factor[1]*(p.b-origin[1])-factor[0]*(p.a-origin[0]);
    }
};
